//! Editable glTF 2.0 for individual buildings and neighbourhoods.
//!
//! This code serves the desktop viewer via Wasm and native tools directly.
//! Process one object at a time. The caller consumes binary fragments as
//! they are produced and prepends the small JSON chunk once offsets are known.
//! Peak working memory therefore depends on the largest feature, not the city.
mod green;
mod route;
mod details;
mod source;
mod writer;

use serde::Deserialize;
use serde_json::Value;
use std::collections::BTreeMap;

type Result<T> = std::result::Result<T,&'static str>;

#[derive(Clone,Copy,Debug,Default,PartialEq)]
struct V(f32,f32,f32);

impl V {
 const UP:Self=Self(0.,1.,0.);
 fn add(self,b:Self)->Self{ Self(self.0+b.0,self.1+b.1,self.2+b.2) }
 fn sub(self,b:Self)->Self{ Self(self.0-b.0,self.1-b.1,self.2-b.2) }
 fn scale(self,t:f32)->Self{Self(self.0*t,self.1*t,self.2*t)}
 fn cross(self,b:Self)->Self{Self(self.1*b.2-self.2*b.1,self.2*b.0-self.0*b.2,self.0*b.1-self.1*b.0)}
 fn norm(self)->f32{self.0*self.0+self.1*self.1+self.2*self.2}
 fn unit(self)->Self{let d=self.norm();if d<1e-19_f32{Self::UP}else{self.scale(1./d.sqrt())}}
 fn coords(self)->[f32;3]{[self.0,self.1,self.2]}
 fn between(self,b:Self,t:f32)->Self{self.add(b.sub(self).scale(t))}
}
fn tint(rgb:u32)->[u8;4]{
 fn linear(ch:u32)->u8{
   let t=(ch&255) as f32/255.;
   let l=if t<=0.04045{t/12.92}else{((t+0.055)/1.055).powf(2.4)};
   (l*255.).round() as u8
 }
 [linear(rgb>>16),linear(rgb>>8),linear(rgb),255]
}
#[derive(Clone,Copy,Default)]
struct Vertex{
 p:V,n:V,color:[u8;4],uv:[f32;2],lamp:[u8;4]
}
impl Vertex{
 fn blend(self,b:Self,t:f32)->Self{
  let byte=|x:u8,y:u8|(x as f32+(y as f32-x as f32)*t).round() as u8;
  Self{p:self.p.between(b.p,t),n:self.n.between(b.n,t).unit(),
    color:std::array::from_fn(|i|byte(self.color[i],b.color[i])),
    uv:std::array::from_fn(|i|self.uv[i]+(b.uv[i]-self.uv[i])*t),
    lamp:std::array::from_fn(|i|byte(self.lamp[i],b.lamp[i]))}
 }
}
#[derive(PartialOrd,Ord,PartialEq,Eq,Clone,Copy,Debug)]
enum Finish{Plaster,Glass,Rail,Metal,Rock,Water,Wood,Ground,Warm,Cool,Red,Green,Leaves,Mark}
#[derive(Default)]
struct Surface{
 points:Vec<Vertex>,triangles:Vec<u32>,uv:bool,light:bool
}
type Layers=BTreeMap<Finish,Surface>;

fn u32at(b:&[u8],at:usize)->u32{
 u32::from_le_bytes(b[at..at+4].try_into().unwrap())
}
fn f32at(b:&[u8],at:usize)->f32{f32::from_bits(u32at(b,at))}

#[derive(Deserialize,Default)]
struct Node{
 name:String,
 #[serde(default)]parent:Option<usize>,
 #[serde(default)]translation:[f64;3],
 #[serde(default)]extras:Value,
 #[serde(default)]reuse:Option<usize>,
 #[serde(default)]scale:Option<f64>,
 #[serde(default)]stretch:Option<[f64;3]>,
 #[serde(default)]yaw:Option<f64>,
}

#[derive(Default)]
pub struct Output{
 nodes:Vec<Value>,roots:Vec<usize>,meshes:Vec<Value>,
 materials:Vec<Value>,material_ids:BTreeMap<Finish,usize>,
 views:Vec<Value>,fields:Vec<Value>,image:Option<usize>,
 written:usize,
 pub fragment:Vec<u8>,
 pub error:Option<&'static str>,
 closed:bool,
}
impl Output{
 /// The packet ABI is shared by JS/wasm and native tests. Each call either
 /// succeeds completely or cancels the file, so stale offsets cannot leak.
 pub fn send(&mut self, op:u32, parent:usize, input:&[u8])->usize{
  if op==1||op==0{*self=Self::default()}
  if op==0{return 1}
  if self.error.is_some()||self.closed{return 0}
  self.fragment.clear();
  let outcome=self.dispatch(op,parent,input);
  match outcome{
   Ok(n)=>{if !self.closed{self.written+=self.fragment.len()} n+1}
   Err(e)=>{self.error=Some(e);self.fragment.clear();0}
  }
 }
 fn dispatch(&mut self,op:u32,id:usize,b:&[u8])->Result<usize>{
  if op>1&&self.roots.is_empty(){return Err("empty scene")}
  if self.written>1_000_000_000{return Err("block exceeds size limit")}
  match op{
   1|2=>self.node(serde_json::from_slice::<Node>(b).map_err(|_|"invalid model node")?),
   3=>{self.source(id,b)?;Ok(id)}
   4=>{self.details(id,b)?;Ok(id)}
   5=>{self.ground(b)?;Ok(0)}
   6=>{self.header()?;self.closed=true;Ok(0)}
   7=>{self.trees(id,b)?;Ok(id)}
   _=>Err("unknown glTF operation")
  }
 }
}

