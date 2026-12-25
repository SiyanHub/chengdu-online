//! Read-only loopback service. No writes, no directory listings, no arbitrary routes.
//! Only the compiled assets, credit notes and named GIS records are public.
use std::{collections::BTreeSet,convert::Infallible,net::{SocketAddr,Ipv4Addr},path::{Path,PathBuf},sync::Arc,time::{Duration,UNIX_EPOCH}};
use crate::archive::Library;
use bytes::Bytes;
use http_body_util::{BodyExt,Full,StreamBody,combinators::UnsyncBoxBody};
use hyper::{Request,Response,StatusCode,Method,body::{Incoming,Frame},server::conn::http1,service::service_fn,header};
use hyper_util::rt::{TokioIo,TokioTimer};
use tokio::net::TcpListener;
use tokio_util::io::ReaderStream;
use futures_util::TryStreamExt;
use percent_encoding::percent_decode_str;
use chengdu_model::grid::{Address,Tile};
use serde_json::{Value,json};
type Body=UnsyncBoxBody<Bytes,std::io::Error>;
const CSP:&str="default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; connect-src 'self' blob:; img-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'";
#[derive(Clone)]
pub struct City{
 root:PathBuf,
 pub keys:BTreeSet<Tile>,
 totals:Value,
 archive:Library,
 port:u16,
}
fn normal_body(b:impl Into<Bytes>)->Body{Full::new(b.into()).map_err(|never| match never{}).boxed_unsync()}
fn answer(code:StatusCode,kind:&'static str,len:usize,body:Body)->Response<Body>{
 Response::builder().status(code).header(header::CONTENT_TYPE,kind).header(header::CONTENT_LENGTH,len)
 .header("X-Chengdu-Engine","rust-201").header("X-Content-Type-Options","nosniff")
 .header(header::CACHE_CONTROL,"no-cache").header("Referrer-Policy","no-referrer")
 .header("Cross-Origin-Resource-Policy","same-origin").header(header::CONTENT_SECURITY_POLICY,CSP)
 .body(body).expect("static response")
}
fn small(code:StatusCode,data:Vec<u8>,head:bool,kind:&'static str)->Response<Body>{
 let len=data.len();
 answer(code,kind,len,normal_body(if head{Vec::new()}else{data}))
}
fn failure(code:StatusCode)->Response<Body>{
 answer(code,"text/plain; charset=utf-8",0,normal_body(""))
}
fn mime(p:&Path)->Option<&'static str>{
 Some(match p.extension()?.to_str()?{
  "html"=>"text/html; charset=utf-8","js"|"mjs"=>"text/javascript; charset=utf-8",
  "css"=>"text/css; charset=utf-8","woff2"=>"font/woff2","json"|"geojson"=>"application/json; charset=utf-8",
  "wasm"=>"application/wasm","png"=>"image/png","jpg"|"jpeg"=>"image/jpeg","webp"=>"image/webp","svg"=>"image/svg+xml",
  "glb"=>"model/gltf-binary","hdr"=>"image/vnd.radiance","bin"|"form"|"tint"=>"application/octet-stream",
  "txt"|"md"=>"text/plain; charset=utf-8",_=>return None,
 })
}
fn asset_path(raw:&str)->Option<PathBuf>{
 let url=percent_decode_str(raw).decode_utf8().ok()?;
 let k=url.strip_prefix('/')?;
 if k.is_empty()||k=="index.html"||k=="next"||k=="next/"{return Some("viewer/next/index.html".into())}
 if k.split('/').any(|s|s.is_empty()||s.starts_with('.')||s.ends_with(['.',' '])||s.contains(['\\',':','\0'])||s.chars().any(char::is_control)){return None}
 let p=Path::new(k);
 mime(p)?;
 if k=="SOURCES.md" || k=="README.md"||k.starts_with("city/")||
   k.starts_with("research/")&&k.ends_with(".md")&&p.components().count()==2{return Some(p.to_owned())}
 if k.starts_with("next/")||k.starts_with("fonts/")||k.ends_with("-LICENSE.txt"){return Some(Path::new("viewer").join(k))}
 Some(Path::new("viewer/next").join(k))
}
fn json_data(p:&Path)->std::io::Result<Value>{
 serde_json::from_slice(&std::fs::read(p)?).map_err(std::io::Error::other)
}
pub fn find(root:&Path,id:&str)->std::io::Result<Value>{
 let table=root.join("city/v2/find");
 if let Some((bucket,num))=Address::shard(id){
  let data=std::fs::read(table.join(format!("{bucket}.bin")))?;
  let rec=Address::lookup(&data,num).ok_or(std::io::ErrorKind::NotFound)?;
  return Ok(json!({"id":id,"x":rec.x,"n":rec.n,"h":rec.height,"key":rec.tile.to_string(),"r":rec.span}))
 }
 if id.starts_with("d:")&&id.len()<70{
  let book=json_data(&table.join("tags.json"))?;
  if let Some(a)=book.get(id){
   return Ok(json!({"id":id,"title":a[0],"x":a[1],"n":a[2],"h":a[3],"key":a[4],"r":a[5]}))
  }
 }
 Err(std::io::ErrorKind::NotFound.into())
}
impl City{
 pub fn new(root:&Path,port:u16)->std::io::Result<Self>{
  let root=root.canonicalize()?;
  let totals=json_data(&root.join("city/v2/summary.json"))?;
  let index=json_data(&root.join("city/v2/geometry.json"))?;
  let keys:BTreeSet<_>=index.as_object().ok_or(std::io::ErrorKind::InvalidData)?.keys().filter_map(|k|Tile::parse(k)).collect();
  if keys.len()!=totals["tiles"].as_u64().unwrap_or_default() as usize||keys.is_empty(){return Err(std::io::Error::other("incomplete city tile map"))}
  let archive=Library::open(&root)?;
  Ok(Self{root,keys,totals,port,archive})
 }
 fn manifest(&self)->Value{json!({"name":"成都 Online","runtime":"Rust","version":env!("CARGO_PKG_VERSION"),"library":self.archive.len(),"gridMetres":4096,"tiles":self.keys.len(),"port":self.port,"contents":self.totals})}
 async fn resolve(&self,path:&Path)->std::io::Result<PathBuf>{
  let local=tokio::fs::canonicalize(self.root.join(path)).await?;
  let valid=["city","viewer","research"].iter().any(|&k|local.starts_with(self.root.join(k)))||local==self.root.join("SOURCES.md")||local==self.root.join("README.md");
  if valid {Ok(local)}else{Err(std::io::ErrorKind::NotFound.into())}
 }
 async fn public(&self,req:&Request<Incoming>,head:bool)->Option<Response<Body>>{
  let local=asset_path(req.uri().path())?;
  if let Some(item)=self.archive.get(&local){
   let media=mime(&local)?;
   let tag=format!("W/\"{:x}.{:08x}\"",item.size,item.crc);
   let hit=req.headers().get(header::IF_NONE_MATCH).and_then(|v|v.to_str().ok())==Some(&tag);
   let status=if hit{StatusCode::NOT_MODIFIED}else{StatusCode::OK};
   let body=if head||hit{normal_body("")}else{normal_body(item.bytes().await.ok()?)};
   let mut r=answer(status,media,item.size,body);
   r.headers_mut().insert(header::ETAG,tag.parse().ok()?);
   return Some(r)
  }
  let p=self.resolve(&local).await.ok()?;
  let media=mime(&p)?;
  let info=tokio::fs::metadata(&p).await.ok()?;
  if !info.is_file(){return None}
  let size=info.len() as usize;
  let stamp=info.modified().ok()?.duration_since(UNIX_EPOCH).ok()?.as_nanos();
  let tag=format!("W/\"{size:x}.{stamp:x}\"");
  if req.headers().get(header::IF_NONE_MATCH).and_then(|v|v.to_str().ok())==Some(&tag){
   let mut r=answer(StatusCode::NOT_MODIFIED,media,size,normal_body(""));
   r.headers_mut().insert(header::ETAG,tag.parse().ok()?);
   return Some(r)
  }
  let body=if head{normal_body("")}
   else if size<524288{normal_body(tokio::fs::read(&p).await.ok()?)}
   else{
    let file=tokio::fs::File::open(&p).await.ok()?;
    BodyExt::boxed_unsync(StreamBody::new(ReaderStream::with_capacity(file,262144).map_ok(Frame::data)))
   };
  let mut r=answer(StatusCode::OK,media,size,body);
  r.headers_mut().insert(header::ETAG,tag.parse().ok()?);
  Some(r)
 }
 /// Group sibling tables in a single response. No persistent duplicate of the 3 GB solid layer.
 async fn packet(&self,raw:&str,head:bool)->Option<Response<Body>>{
  let tile=Tile::parse(raw)?;
  if !self.keys.contains(&tile){return None}
  let files=[("solid","json"),("solid","tint"),("solid","bin"),("field","png"),("solid","form"),("precinct","bin"),("porches","bin"),("solid","glb")];
  let parts=futures_util::future::try_join_all(files.iter().map(|&(part,suffix)|async move{
   let path=PathBuf::from(format!("city/v2/{part}/{tile}.{suffix}"));
   if let Some(item)=self.archive.get(&path){return item.bytes().await}
   let checked=self.resolve(&path).await?;
   tokio::fs::read(checked).await
  })).await.ok()?;
  let count=parts[4].len();
  if parts[1].len()!=4*count||parts[2].len()!=6*count||parts[5].len()!=2*count||parts[6].len()!=8*count{return None}
  let mut bytes=Vec::with_capacity(40+parts.iter().map(|p|p.len()+3).sum::<usize>());
  bytes.extend_from_slice(b"CDM2");
  bytes.extend_from_slice(&(count as u32).to_le_bytes());
  for b in &parts{bytes.extend_from_slice(&(b.len() as u32).to_le_bytes())}
  for b in parts{bytes.extend_from_slice(&b);bytes.resize(bytes.len().next_multiple_of(4),0)}
  Some(small(StatusCode::OK,bytes,head,"application/octet-stream"))
 }
 async fn serve(self:Arc<Self>,req:Request<Incoming>)->Result<Response<Body>,Infallible>{
  let host=req.headers().get(header::HOST).and_then(|v|v.to_str().ok()).unwrap_or("");
  if host!=format!("127.0.0.1:{}",self.port)&&host!=format!("localhost:{}",self.port){return Ok(failure(StatusCode::MISDIRECTED_REQUEST))}
  let head=req.method()==Method::HEAD;
  if !head&&req.method()!=Method::GET{return Ok(failure(StatusCode::METHOD_NOT_ALLOWED))}
  let path=req.uri().path();
  let json=|item:Value|small(StatusCode::OK,item.to_string().into_bytes(),head,"application/json; charset=utf-8");
  let result=if path=="/engine/info"{Some(json(self.manifest()))}
    else if let Some(k)=path.strip_prefix("/engine/tile/"){self.packet(k,head).await}
    else if let Some(id)=path.strip_prefix("/engine/id/"){
     let root=self.root.clone();let oid=id.to_owned();
     tokio::task::spawn_blocking(move||find(&root,&oid)).await.ok().and_then(Result::ok).map(json)
    }else{self.public(&req,head).await};
  Ok(result.unwrap_or_else(||failure(StatusCode::NOT_FOUND)))
 }
}
pub struct Server{
 pub home:String,
 listener:TcpListener,
 data:Arc<City>,
}
impl Server{
 pub async fn open(root:&Path,preferred:u16)->std::io::Result<Self>{
  let mut error=None;
  for port in preferred..=preferred.saturating_add(19){
   let bind=SocketAddr::from((Ipv4Addr::LOCALHOST,port));
   match TcpListener::bind(bind).await{
    Ok(listener)=>{
     let assigned=listener.local_addr()?.port();
     let home=format!("http://127.0.0.1:{assigned}/");
     return Ok(Self{home,listener,data:Arc::new(City::new(root,assigned)?)})
    },
    Err(e)=>error=Some(e)
   }
  }
  Err(error.unwrap_or_else(||std::io::Error::other("no loopback port")))
 }
 pub async fn run(self)->std::io::Result<()>{
  let limits=Arc::new(tokio::sync::Semaphore::new(40));
  loop{
   let permit=limits.clone().acquire_owned().await.map_err(std::io::Error::other)?;
   let (stream,remote)=self.listener.accept().await?;
   if !remote.ip().is_loopback(){continue}
   stream.set_nodelay(true)?;
   let data=self.data.clone();
   tokio::spawn(async move{
    let _guard=permit;
    let _result=http1::Builder::new().keep_alive(true).timer(TokioTimer::new()).header_read_timeout(Duration::from_secs(30))
     .serve_connection(TokioIo::new(stream),service_fn(move|req|data.clone().serve(req))).await;
   });
  }
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn public_paths(){
  assert_eq!(asset_path("/").unwrap(),Path::new("viewer/next/index.html"));
  for bad in ["/cache/raw.pkl","/Cargo.toml","/./index.html","/raw/data.tif","//","/%2e%2e/raw/1.js"]{assert!(asset_path(bad).is_none())}
  assert_eq!(asset_path("/city/v2/solid/0_0.glb").unwrap(),Path::new("city/v2/solid/0_0.glb"))
 }
}
