//! Selection, address and neighborhood records used by both desktop and WebAssembly.
use crate::TILE_METRES;
use serde::Serialize;
#[derive(Clone,Copy,Debug,Eq,PartialEq,Hash,Ord,PartialOrd,Serialize)]
pub struct Tile(pub i16,pub i16);
impl Tile {
 pub fn parse(key:&str)->Option<Self>{
  let (x,y)=key.split_once('_')?;
  let t=Self(x.parse().ok()?,y.parse().ok()?);
  if t.0.unsigned_abs()>99 || t.1.unsigned_abs()>99 || t.to_string()!=key {return None}
  Some(t)
 }
 pub fn at(x:f64,n:f64)->Self{
  Self((x/TILE_METRES+0.5).floor() as i16,(n/TILE_METRES+0.5).floor() as i16)
 }
 pub fn origin(self)->[f64;2]{[TILE_METRES*(self.0 as f64),TILE_METRES*(self.1 as f64)]}
}
impl std::fmt::Display for Tile{
 fn fmt(&self,f:&mut std::fmt::Formatter<'_>)->std::fmt::Result{write!(f,"{}_{}",self.0,self.1)}
}
pub fn select(x:f64,n:f64,d:f64,eye_x:f64,eye_n:f64,known:&[Tile])->Vec<Tile>{
 if !(0.0..23500.).contains(&d)||![x,n,eye_x,eye_n].iter().all(|t|t.is_finite()){return vec![]}
 let center=Tile::at(x,n);
 let (vx,vn)=(x-eye_x,n-eye_n);
 let mag=vx.hypot(vn);
 let norm=if mag==0.{1.}else{mag};
 let radius=(d*1.24).clamp(3550.,9400.);
 let mut near=Vec::with_capacity(64);
 for &key in known{
  if center.0.abs_diff(key.0)>4 || center.1.abs_diff(key.1)>4{continue}
  let [ox,on]=key.origin();
  let (a,b)=(ox-x,on-n);
  let edge=(a.abs()-2048.).max(0.).hypot((b.abs()-2048.).max(0.));
  let along=(a*vx+b*vn)/norm;
  if edge<=radius && along>=-d-2650. {near.push((edge+0.1*a.hypot(b)-0.06*along,key))}
 }
 near.sort_unstable_by(|a,b|a.0.total_cmp(&b.0).then(a.1.cmp(&b.1)));
 near.into_iter().take(if d<3600.{10}else{14}).map(|it|it.1).collect()
}
/// Little-endian c/w/r address shard. Coordinates are centimetres, heights decimetres.
#[derive(Debug,Clone,Copy,PartialEq,Serialize)]
pub struct Address{
 pub number:u32,pub x:f64,pub n:f64,pub height:f64,pub tile:Tile,pub span:f64,
}
impl Address{
 pub const SIZE:usize=18;
 pub fn parse(bytes:&[u8])->Option<Self>{
  if bytes.len()!=Self::SIZE{return None}
  let u32_at=|i| u32::from_le_bytes(bytes[i..i+4].try_into().unwrap());
  let u16_at=|i| u16::from_le_bytes(bytes[i..i+2].try_into().unwrap());
  Some(Self{number:u32_at(0),x:u32_at(4) as i32 as f64/100.,n:u32_at(8) as i32 as f64/100.,
   height:u16_at(12) as f64/10.,tile:Tile(bytes[14] as i8 as i16,bytes[15] as i8 as i16),span:u16_at(16) as f64/10.})
 }
 pub fn find_offset(buf:&[u8],needle:u32)->Option<usize>{
  if !buf.len().is_multiple_of(Self::SIZE){return None}
  let tag=needle.to_le_bytes();
  buf.chunks_exact(Self::SIZE).position(|row|row[0..4]==tag).map(|j|j*Self::SIZE)
 }
 pub fn lookup(buf:&[u8],needle:u32)->Option<Self>{
  let p=Self::find_offset(buf,needle)?; Self::parse(&buf[p..p+Self::SIZE])
 }
 pub fn shard(id:&str)->Option<(String,u32)>{
  let (prefix,value)=id.split_at_checked(1)?;
  let n=value.parse::<u32>().ok()?;
  let keys=match prefix{"c"=>256,"w"=>32,"r"=>1,_=>return None};
  if n.to_string()!=value{return None}
  Some((format!("{}{}",prefix,n%keys),n))
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn origin_and_selection(){
  assert_eq!(Tile::at(-2048.,2048.),Tile(0,1));
  assert_eq!(Tile::at(2048.,-2048.01),Tile(1,-1));
  let many:Vec<_>=(-5..6).flat_map(|x|(-5..6).map(move|y|Tile(x,y))).collect();
  let got=select(0.,0.,230.,0.,-200.,&many);
  assert_eq!(got[0],Tile(0,0));assert!(!got.contains(&Tile(0,-1)));
  assert!(select(0.,0.,24000.,0.,0.,&many).is_empty());
  assert_eq!(select(101.,69.,20500.,0.,0.,&many).len(),14);
  for k in ["0_1/", "bad","01_0","0_0_1","-0_0"]{assert!(Tile::parse(k).is_none())}
 }
 #[test]fn address(){
  let mut data=[0;36];data[18]=128;data[18+15]=255;
  data[22..26].copy_from_slice(&(-122i32).to_le_bytes());
  let a=Address::lookup(&data,128).unwrap();
  assert_eq!(a.tile,Tile(0,-1));assert_eq!(a.x,-1.22);
  assert!(Address::lookup(&data[1..],128).is_none());
  assert_eq!(Address::shard("w33"),Some(("w1".to_owned(),33)));
  assert!(Address::shard("u-1").is_none());
 }
}