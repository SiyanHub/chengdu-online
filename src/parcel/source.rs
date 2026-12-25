//! Rebase and weld source meshes. A block is a square on the tangent plane.
//! Clip the paving and waterways to the exact square, interpolate edge
//! attributes there, and leave whole building assemblies at their own pivots.
use super::*;
use Finish::*;

const UV:u32=1;
const LAMP:u32=2;
const GROUND:u32=4;
const FLOOR:u32=8;
const LANDSCAPE:u32=16;
const GLOW:u32=32;
const SHORT:u32=64;
const WALL:u32=128;
const ROOF:u32=256;
const ROAD:u32=512;

struct Source<'a>{
 points:usize,delta:V,flags:u32,start:usize,clip:f32,origin:V,
 dx:f32,dz:f32,scale:f32,top:f32,wall:[u8;4],
 pos:&'a[u8],normal:&'a[u8],color:&'a[u8],uv:&'a[u8],lamp:&'a[u8],roof:&'a[u8],ix:&'a[u8]
}
impl<'a> Source<'a>{
 fn read(b:&'a[u8])->Result<Self>{
  if b.len()<64{return Err("truncated mesh")}
  let points=u32at(b,0) as usize;
  let count=u32at(b,4) as usize;
  let flags=u32at(b,8);
  let start=u32at(b,12) as usize;
  if points>6_000_000||count>12_000_000||!count.is_multiple_of(3){return Err("mesh count out of range")}
  let stride=28+8*usize::from(flags&UV!=0)+4*usize::from(flags&LAMP!=0)+4*usize::from(flags&ROOF!=0);
  let step=if flags&SHORT==0{4}else{2};
  if b.len()!=64+points*stride+step*count{return Err("wrong mesh length")}
  let delta=V(f32at(b,16),f32at(b,20),f32at(b,24));
  let clip=f32at(b,28);
  let (dx,dz,scale,top)=(f32at(b,32),f32at(b,36),f32at(b,40),f32at(b,44));
  let wall=tint(u32at(b,48));let origin=V(f32at(b,52),0.,f32at(b,56));
  let mut offset=64;
  let mut read=|w:usize|{let i=offset;offset+=points*w;&b[i..offset]};
  let pos=read(12);let normal=read(12);let color=read(4);
  let uv=read(if flags&UV==0{0}else{8});let lamp=read(if flags&LAMP==0{0}else{4});
  let roof=read(if flags&ROOF==0{0}else{4});
  Ok(Self{points,delta,flags,start,clip,origin,dx,dz,scale,top,wall,pos,normal,color,uv,lamp,roof,ix:&b[offset..]})
 }
 fn vertex(&self,i:usize)->Vertex{
  let t=|bytes:&[u8]|V(f32at(bytes,12*i),f32at(bytes,12*i+4),f32at(bytes,12*i+8));
  let r=|v:V|V(v.0*self.dx-v.2*self.dz,v.1,v.2*self.dx+v.0*self.dz);
  let mut p=r(t(self.pos)).scale(self.scale).add(self.delta);
  let n=r(t(self.normal));
  let at=i*4;
  let lamp=if self.lamp.is_empty(){[0;4]}else{self.lamp[at..at+4].try_into().unwrap()};
  let mut color:[u8;4]=self.color[at..at+4].try_into().unwrap();
  color[3]=255;
  if self.flags&FLOOR!=0{
    if p.1<0.005{p.1=0.}
    if (p.1-self.top).abs()<0.006{p.1=self.top}
  }
  if self.flags&WALL!=0&&n.1.abs()<0.43{color=self.wall}
  if !self.roof.is_empty()&&n.1>0.45{
   let alpha=self.roof[at+3]as f32*(0.47/255.);
   for (c,&r) in color[..3].iter_mut().zip(&self.roof[at..at+3]){
     *c=(*c as f32*(1.-alpha)+255.*(r as f32/255.).powf(2.2)*alpha).round() as u8
   }
  }
  let uv=if self.flags&GROUND!=0{
   [0.5+p.0/(2.*self.clip),0.5+p.2/(2.*self.clip)]
  }else if self.uv.is_empty(){[0.;2]}else{[f32at(self.uv,i*8),f32at(self.uv,i*8+4)]};
  Vertex{p,n,color,uv,lamp}
 }
 fn finish(&self,v:&Vertex)->Finish{
  if self.flags&GROUND!=0{return Ground}
  if self.flags&ROAD!=0{return Rock}
  if self.flags&GLOW!=0{return Warm}
  let [r,g,b,tag]=v.lamp;
  if r.max(g).max(b)>98&&tag!=50{return if b>r{Cool}else{Warm}}
  match tag{
   1|2|3|49|51|55|85..=96=>Rock,
   4=>Wood,
   5|8|11|12|14|15=>Metal,
   6|13|52=>Glass,
   7|53|54=>Leaves,
   50=>Water,
   _ if self.flags&LANDSCAPE!=0=>Rock,
   _=>Plaster
  }
 }
 fn emit(&self,layers:&mut Layers)->Result<()>{
  let short=self.flags&SHORT!=0;
  let step=if short{2}else{4};
  let mut remap=vec![None;self.points];
  let clip=self.clip;
  let mut poly=Vec::with_capacity(10);
  let mut result=Vec::with_capacity(10);
  for face in self.ix.chunks_exact(step*3){
   let mut keys=[0;3];
   for (i,k) in keys.iter_mut().enumerate(){
    let j=i*step;
    let idx=if short{u16::from_le_bytes([face[j],face[j+1]]) as usize}else{u32at(face,j)as usize};
    if idx<self.start||idx-self.start>=self.points{return Err("bad triangle index")}
    *k=idx-self.start
   }
   if keys[0]==keys[1]||keys[0]==keys[2]||keys[1]==keys[2]{continue}
   let mut vs=keys.map(|i|self.vertex(i));
   let norm=vs[1].p.sub(vs[0].p).cross(vs[2].p.sub(vs[0].p));
   if norm.norm()<1e-18{continue}
   for v in &mut vs{if v.n.norm()<1e-10{v.n=norm.unit()}}
   let mat=self.finish(&vs[0]);
   let mut cut=false;
   if clip>0.{
    let world=vs.map(|v|v.p.add(self.origin));
    if world.iter().all(|p|p.0< -clip)||world.iter().all(|p|p.0>clip)
     ||world.iter().all(|p|p.2< -clip)||world.iter().all(|p|p.2>clip){continue}
    cut=world.iter().any(|p|p.0.abs()>clip||p.2.abs()>clip);
   }
   if cut{
    poly.clear();poly.extend(vs);
    crop(&mut poly,&mut result,self.origin,clip);
    if poly.len()<3{continue}
   }
   if self.flags&ROAD!=0{
    route::paint(layers,if cut{&poly}else{&vs});
    if vs[0].lamp[0]==15{continue}
   }
   let s=layers.entry(mat).or_default();
   s.uv=self.flags&(GROUND|UV)!=0;s.light=self.flags&LAMP!=0&&self.flags&ROAD==0;
   if cut{
     for i in 2..poly.len(){
       let [a,b,c]=[poly[0],poly[i-1],poly[i]];
       if b.p.sub(a.p).cross(c.p.sub(a.p)).norm()<1e-18{continue}
       let j=s.points.len()as u32;
       s.points.extend([a,b,c]);s.triangles.extend([j,j+1,j+2])
     }
   }else{
     for (idx,vertex) in keys.into_iter().zip(vs){
      if let Some((f,i))=remap[idx]&&f==mat{s.triangles.push(i);continue}
      let j=s.points.len() as u32;remap[idx]=Some((mat,j));
      s.triangles.push(j);s.points.push(vertex)
     }
   }
  }
  Ok(())
 }
}
fn crop(poly:&mut Vec<Vertex>,result:&mut Vec<Vertex>,origin:V,bound:f32){
 for (x,s) in [(true,1.),(true,-1.),(false,1.),(false,-1.)]{
  let d=|p:V|bound-s*if x{p.0+origin.0}else{p.2+origin.2};
  if poly.len()<3{return}
  let mut a=poly[poly.len()-1];let mut lo=d(a.p);
  result.clear();
  for &b in poly.iter(){
   let hi=d(b.p);
   if (lo<0.)!=(hi<0.){
    let mut v=a.blend(b,lo/(lo-hi));
    if x{v.p.0=s*bound-origin.0}else{v.p.2=s*bound-origin.2}
    result.push(v)
   }
   if hi>=0.{result.push(b)}
   a=b;lo=hi
  }
  std::mem::swap(result,poly)
 }
}
impl Output{
 pub(super) fn source(&mut self,id:usize,b:&[u8])->Result<()>{
  let mut layers=Layers::new();
  Source::read(b)?.emit(&mut layers)?;
  self.layer(id,"",layers)
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn clip_with_height(){
  let mut p=[(-10.,-5.),(8.,-6.),(0.,12.)].map(|(x,z)|Vertex{p:V(x,x+z*2.,z),..Default::default()}).to_vec();
  crop(&mut p,&mut Vec::new(),V(1.,0.,-1.),2.);
  assert_eq!(p.len(),4);
  for v in p{
   let V(x,y,z)=v.p;
   assert_eq!((x+1.).abs(),2.);assert_eq!((z-1.).abs(),2.);
   assert!((x+z*2.-y).abs()<1e-4)
  }
 }
}
