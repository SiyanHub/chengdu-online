//! Deterministic wall, roof and window construction in the local metre frame.
//! A packet stores 16 floats per part. The three basis columns may contain
//! pitch or shear. Cross the actual edges, not the unsheared basis.
use super::*;
use Finish::*;

#[derive(Clone,Copy)]
struct Basis{mid:V,a:V,b:V,c:V}

impl Surface{
 fn quad(&mut self,mid:V,h:V,k:V,color:[u8;4]){
  let n=h.cross(k).unit();
  let start=self.points.len() as u32;
  let u=h.scale(0.5);let v=k.scale(0.5);
  for p in [mid.sub(u).sub(v),mid.add(u).sub(v),mid.add(u).add(v),mid.sub(u).add(v)]{
    self.points.push(Vertex{p,n,color,..Default::default()})
  }
  for i in [0,1,2,0,2,3]{self.triangles.push(start+i)}
 }
 fn block(&mut self,t:Basis,color:[u8;4]){
  for (axis,h,k) in [(t.a,t.b,t.c),(t.b,t.c,t.a),(t.c,t.a,t.b)]{
    self.quad(t.mid.add(axis.scale(0.5)),h,k,color);
    self.quad(t.mid.sub(axis.scale(0.5)),k,h,color);
  }
 }
}
fn bucket(tag:usize)->Finish{
 match tag{
  1|4=>Warm,2|6=>Cool,3=>Red,5=>Green,
  14|15|19|52=>Glass,41=>Rail,
  11..=13|17|20|23|24|54=>Metal,
  21=>Leaves,22=>Wood, _=>Plaster
 }
}
struct Part{
 center:V,
 across:V,
 out:V,
 w:f32,h:f32,d:f32,
 tint:[u8;4],
 tag:usize,
 grade:f32,fall:f32,shear:f32,
 mode:usize,detail:usize,accent:u32,
}
impl Part{
 fn read(b:&[u8])->Result<Self>{
  let a:[f32;16]=std::array::from_fn(|i|f32at(b,i*4));
  if !a.into_iter().all(f32::is_finite){return Err("invalid part")}
  let [x,y,z,u,v,w,h,d,rgb,tag,grade,fall,shear,mode,detail,accent]=a;
  if w<=0.||h<=0.||d<=0.||w.max(h).max(d)>2000.||u*u+v*v<0.01{return Err("invalid basis")}
  Ok(Self{center:V(x,y,z),across:V(u,0.,v),out:V(-v,0.,u),w,h,d,tint:tint(rgb as u32),tag:tag as usize,grade,fall,shear,mode:mode as usize,detail:detail as usize,accent:accent as u32})
 }
 fn center_at(&self,x:f32,y:f32,z:f32)->V{
  self.center.add(self.across.scale(x)).add(V::UP.scale(y)).add(self.out.scale(z))
 }
 fn block(&self,layers:&mut Layers){
  let a=self.across.scale(self.w).add(self.out.scale(self.shear)).add(V::UP.scale(self.grade));
  let b=V::UP.scale(self.h);
  let c=self.out.scale(self.d).add(V::UP.scale(self.fall));
  let surface=layers.entry(bucket(self.tag)).or_default();
  surface.block(Basis{mid:self.center,a,b,c},self.tint);
  // Slatted units and enclosed verandas need physical subdivisions in a
  // static file because the original material is procedural.
  if self.detail<3||self.fall!=0.||self.grade!=0.||self.shear!=0.{return}
  let plane=self.d*0.5+0.006;
  if self.tag==52&&self.w>0.72&&self.h>0.55{
   let n=(self.w/0.76).round().clamp(2.,12.) as i32;
   let frames=layers.entry(Metal).or_default();
   let col=tint(0xadb6b4);
   for i in 0..=n{
    let pt=self.center_at(self.w*(i as f32/n as f32-0.5),0.,plane);
    frames.quad(pt,self.across.scale(0.041),b,col)
   }
   let pt=self.center_at(0.,self.h*0.24,plane+0.004);
   frames.quad(pt,a,V::UP.scale(0.046),col)
  }else if self.tag==11&&self.w>0.5&&self.h>0.32{
   let unit=layers.entry(Metal).or_default();
   let center=self.center_at(-self.w*0.087,0.,plane);
   let radius=self.h.min(self.w*0.68)*0.421;
   let dark=tint(0x454d4c);let grille=tint(0xa7a99d);
   let first=unit.points.len() as u32;
   const SEGMENTS:u32=20;
   for i in 0..=SEGMENTS{
    let theta=i as f32*std::f32::consts::TAU/SEGMENTS as f32;
    let p=if i==0{center}else{center.add(self.across.scale(radius*theta.cos())).add(V::UP.scale(radius*theta.sin()))};
    unit.points.push(Vertex{p,n:self.out,color:dark,..Default::default()});
    if i>0{unit.triangles.extend([first,first+i,first+i%SEGMENTS+1])}
   }
   for i in -3..=3{
    let dy=i as f32*0.24;
    let pt=center.add(V::UP.scale(dy*radius)).add(self.out.scale(0.003));
    unit.quad(pt,self.across.scale(radius*2.*(1.-dy*dy).sqrt()),V::UP.scale(0.014),grille)
   }
  }
 }
 fn window(&self,layers:&mut Layers){
  // Group all apartment panes per wall; keeping the sashes separate from
  // the continuous source shell makes their inferred status reversible.
  let span=self.w;let height=self.h;let level=self.detail;
  let pt=self.center_at(0.,0.,self.d);
  let frame=tint(self.accent);
  let panes=self.mode.clamp(1,5);
  let face=layers.entry(Glass).or_default();
  face.quad(pt,self.across.scale(span),V::UP.scale(height),self.tint);
  if level<1{return}
  let bars=layers.entry(Metal).or_default();
  let width=if level==1{0.05}else{0.046_f32.min(span*0.067).min(height*0.08)};
  let stile=self.across.scale(width);
  let offset=self.d+0.021;
  let vertical=V::UP.scale(height);
  for i in 1..panes{
   let c=self.center_at(span*(i as f32/panes as f32-0.5),0.,offset);
   bars.quad(c,stile,vertical,frame)
  }
  if level<2{return}
  let horizontal=self.across.scale(span);
  if height>0.73{
   let c=self.center_at(0.,height*0.258,offset+0.004);
   bars.quad(c,horizontal,V::UP.scale(width*0.86),frame);
  }
  for s in [-1.,1.]{
   let c=self.center_at(s*(span-width)*0.5,0.,offset+0.009);
   bars.quad(c,stile,vertical,frame);
   let c=self.center_at(0.,s*(height-width)*0.5,offset+0.009);
   bars.quad(c,self.across.scale(span-2.*width),V::UP.scale(width),frame)
  }
  if level<3{return}
  let side=self.out.scale(offset+0.029);
  let shade=frame.map(|c|(c as f32*0.69) as u8);
  let stone=[shade[0],shade[1],shade[2],255];
  for s in [-1.,1.]{
   let c=self.center_at(s*span*0.5,0.,(offset+0.009)*0.5-0.01);
   bars.quad(c,vertical.scale(s),side,stone);
   let c=self.center_at(0.,s*height*0.5,(offset+0.009)*0.5-0.01);
   bars.quad(c,side.scale(s),horizontal,stone);
   let c=self.center_at(s*(span*0.5-width),0.,self.d+0.015);
   bars.quad(c,self.out.scale(0.03*s),vertical,stone);
   let c=self.center_at(0.,s*(height*0.5-width),self.d+0.015);
   bars.quad(c,horizontal,self.out.scale(0.03*s),stone)
  }
 }
}
impl Output{
 pub(super) fn details(&mut self,id:usize,b:&[u8])->Result<()>{
  if b.is_empty()||!b.len().is_multiple_of(64)||b.len()>64*8192{return Err("invalid workshop batch")}
  let mut layers=Layers::new();
  for bytes in b.chunks_exact(64){
    let shape=Part::read(bytes)?;
    if shape.mode==0{shape.block(&mut layers)}else{shape.window(&mut layers)}
  }
  self.layer(id,"",layers)
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test] fn rotated_tilted_faces(){
  let mut s=Surface::default();
  let t=Basis{mid:V(6.,11.,2.),a:V(3.,1.2,-4.),b:V(0.,0.15,0.),c:V(0.8,-0.3,0.6)};
  s.block(t,[128;4]);
  assert_eq!((s.points.len(),s.triangles.len()),(24,36));
  for ids in s.triangles.chunks_exact(3){
    let p=s.points[ids[0] as usize];let a=s.points[ids[1] as usize].p;let b=s.points[ids[2] as usize].p;
    let d=p.p.sub(t.mid);
    assert!(d.0*p.n.0+d.1*p.n.1+d.2*p.n.2>0.);
    assert!(p.n.sub(a.sub(p.p).cross(b.sub(p.p)).unit()).norm()<1e-7)
  }
 }
 #[test]fn neutral_color(){
  assert_eq!(tint(0xffffff),[255;4]);
  assert_eq!(tint(0x0080ff),[0,55,255,255]);
 }
}
