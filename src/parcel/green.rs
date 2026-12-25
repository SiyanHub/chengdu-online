//! Low-poly street trees for metric exports. Share each master mesh between
//! planted positions. The anisotropic scale preserves individual trunk height
//! and the remotely inferred canopy radius without billboard geometry.
use super::*;
use std::f32::consts::TAU;
struct Sequence(u32);
impl Sequence{
 fn next(&mut self)->f32{
   self.0=self.0.wrapping_mul(1664525).wrapping_add(1013904223);
   (self.0>>8) as f32/16777216.
 }
}
fn hue(c:[u8;4],v:f32)->[u8;4]{
 let [r,g,b,_]=c;[(v*r as f32)as u8,(v*g as f32)as u8,(v*b as f32)as u8,255]
}
fn wood(s:&mut Surface,a:V,b:V,r:f32,t:f32){
 let d=b.sub(a).unit();
 let x=d.cross(if d.1.abs()>0.86{V(1.,0.,0.)}else{V::UP}).unit();
 let y=d.cross(x);
 let offset=s.points.len()as u32;
 for n in 0..5{
  let (sn,cs)=(TAU*(n as f32)/5.).sin_cos();
  let normal=x.scale(cs).add(y.scale(sn));
  for (p,rad) in [(a,r),(b,t)]{
   s.points.push(Vertex{p:p.add(normal.scale(rad)),n:normal,color:tint(0x63513b),..Default::default()});
  }
  let i=offset+2*n;let j=offset+(2*n+2)%10;
  s.triangles.extend([i,j,i+1,i+1,j,j+1]);
 }
}
fn tuft(s:&mut Surface,point:V,w:f32,h:f32,c:[u8;4],rng:&mut Sequence){
 // Three staggered rings between two poles with modest radial perturbation.
 let phase=rng.next()*TAU;
 let bottom=s.points.len()as u32;
 s.points.push(Vertex{p:point.sub(V::UP.scale(h)),n:V(0.,-1.,0.),color:hue(c,0.43),..Default::default()});
 const K:u32=6;
 for layer in 0..3{
  let low=bottom+1+layer*K;
  let y=layer as f32*0.565-0.565;
  for k in 0..K{
   let a=phase+(k as f32+0.5*layer as f32+0.13*rng.next())*TAU/(K as f32);
   let (u,v)=a.sin_cos();
   let r=(1.-y*y).sqrt()*(0.834+0.28*rng.next());
   let dh=y+0.321*(rng.next()-0.5);
   let p=point.add(V(u*r*w,dh*h,v*r*w));
   let n=V(u,w/h*dh+0.264,v).unit();
   let color=hue(c,0.933+y*0.391+0.42*(rng.next()-0.5));
   s.points.push(Vertex{p,n,color,..Default::default()});
   let i=low+k;let j=low+(k+1)%K;
   if layer==0{s.triangles.extend([bottom,j,i])}
   else{s.triangles.extend([i-K,j-K,i,i,j-K,j])}
   if layer==2{s.triangles.extend([i,j,low+K])}
  }
 }
 s.points.push(Vertex{p:point.add(V::UP.scale(h)),n:V::UP,color:hue(c,1.53),..Default::default()})
}
fn tree(kind:usize,variant:usize)->Layers{
 let mut layers=Layers::new();
 let mut rng=Sequence(6040538+kind as u32*1037+variant as u32*93);
 let c=hue(tint([0x60773e,0x7b914c,0xc49730,0x405e41][kind]),[0.74,1.,1.15][variant]);
 let mut bark=Surface::default();
 let mut leaves=Surface::default();
 let fork=V(0.017,0.286,0.);
 wood(&mut bark,V(0.,-0.033,0.),fork,0.057,0.037);
 wood(&mut bark,fork,V(-0.02,0.853,0.),0.042,0.011);
 let count=[11,10,12,15][kind];
 for k in 0..count{
  let f=k as f32/count as f32;
  let (u,v)=(2.39996*k as f32+rng.next()*0.44).sin_cos();
  let r=if kind==3{0.73*(1.-f)+0.02}else{0.67*(1.-f*f).sqrt()};
  let w=if kind==3{0.321*(1.-f)+0.18}else if kind==2{0.323}else{0.371};
  let h=if kind==3{0.187}else{0.182+0.041*rng.next()};
  let center=V(r*u,if kind==3{0.372+f*0.433}else{0.464+f*0.343+0.034*rng.next()},r*v);
  wood(&mut bark,fork.add(V::UP.scale(0.41*f)),center,0.019,0.006);
  tuft(&mut leaves,center,w,h,hue(c,0.693+f*0.37+0.193*rng.next()),&mut rng)
 }
 tuft(&mut leaves,V(0.,0.835,0.),0.33,0.165,hue(c,1.17),&mut rng);
 layers.insert(Finish::Wood,bark);
 layers.insert(Finish::Leaves,leaves);layers
}
impl Output{
 pub(super) fn trees(&mut self,id:usize,b:&[u8])->Result<()>{
  if !b.len().is_multiple_of(32)||b.len()>32*50000{return Err("invalid trees")}
  let mut prototypes=[[None;3];4];
  for (i,buf) in b.chunks_exact(32).enumerate(){
   let a:[f32;8]=std::array::from_fn(|k|f32at(buf,k*4));
   if !a.iter().all(|v|v.is_finite()){return Err("invalid tree dimension")}
   let [x,y,z,h,r,t,seed,v]=a;
   if h<=0.1||r<=0.01{continue}
   let kind=(t as usize).min(3);
   let var=(v as usize).min(2);
   let reuse=prototypes[kind][var];
   let node=self.node(Node{name:format!("乔木 {:04}",i+1),parent:Some(id),translation:[x as f64,y as f64,z as f64],
    yaw:Some((-seed*TAU) as f64),stretch:Some([r as f64,h as f64,r as f64]),reuse,..Default::default()})?;
   if reuse.is_none(){
    self.layer(node,"",tree(kind,var))?;
    prototypes[kind][var]=Some(node)
   }
  }
  Ok(())
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn usable_growth(){
  for k in 0..4{for v in 0..3{
   for surface in tree(k,v).values(){
    for i in &surface.triangles{assert!((*i as usize)<surface.points.len())}
    for p in &surface.points{assert!((p.n.norm()-1.).abs()<1e-5)}
   }
  }}
 }
}
