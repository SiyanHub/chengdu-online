#![cfg_attr(all(windows,feature="desktop",not(debug_assertions)),windows_subsystem="windows")]
mod service;
mod archive;
#[cfg(all(windows,feature="desktop"))]
mod desktop;
use std::{path::PathBuf,io};
use service::Server;
use chengdu_model::geo::{self,ORIGIN};
fn root()->io::Result<PathBuf>{
 let mut options=Vec::new();
 if let Ok(exe)=std::env::current_exe(){options.extend(exe.ancestors().skip(1).take(2).map(|p|p.to_path_buf()))}
 options.push(std::env::current_dir()?);
 options.into_iter().find(|p|p.join("city/v2/summary.json").is_file()&&p.join("viewer/next/index.html").is_file()).ok_or_else(||io::Error::other("请将程序放在 city 和 viewer 文件夹旁边"))
}
fn spawn()->Result<(),Box<dyn std::error::Error>>{
 let root=root()?;
 let args:Vec<_>=std::env::args().skip(1).collect();
 let value=|flag:&str|args.iter().position(|s|s==flag).and_then(|i|args.get(i+1));
 if args.iter().any(|s|s=="--verify-library"){
  let base=root.canonicalize()?;
  archive::Library::open(&base)?.verify(&base)?;
  return Ok(())
 }
 if let Some(oid)=value("--find"){
  let mut x=service::find(&root,oid)?;
  let point=geo::inverse(x["x"].as_f64().unwrap_or(0.),x["n"].as_f64().unwrap_or(0.),ORIGIN);
  x["wgs84"]=serde_json::json!(point);println!("{x}");return Ok(())
 }
 let pocket=std::fs::read(root.join("city/v2/summary.json")).ok()
  .and_then(|bytes|serde_json::from_slice::<serde_json::Value>(&bytes).ok())
  .is_some_and(|v|v["edition"]=="jinli");
 let port=match value("--port"){Some(s)=>s.parse()?,None=>if pocket{18821}else{18761}};
 let rt=tokio::runtime::Builder::new_multi_thread().worker_threads(4).enable_all().build()?;
 let server=rt.block_on(Server::open(&root,port))?;
 let url=server.home.clone();
 println!("{url}");
 #[cfg(all(windows,feature="desktop"))]
 if !args.iter().any(|q|q=="--serve"||q=="--open"){
  let check=args.iter().any(|s|s=="--self-test");
  let spot=value("--spot").and_then(|s|s.parse::<usize>().ok()).unwrap_or_default();
  let background=rt.spawn(server.run());
  if let Err(err)=desktop::run(&root,url.clone(),check,spot,pocket){
   if check{return Err(err)}
   eprintln!("WebView2 · {err}");
   open::that_detached(&url)?;
   rt.block_on(background)??;
  }
  return Ok(())
 }
 if args.iter().any(|v|v=="--open"){open::that_detached(&url)?;}
 rt.block_on(server.run())?;
 Ok(())
}
fn main(){
 if let Err(e)=spawn(){eprintln!("成都 Online · {e}");std::process::exit(1)}
}
