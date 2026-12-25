//! Bake street markings into their own editable surfaces. Each painted band is
//! clipped in the road's curvilinear (metre) UV frame on each source triangle.
//! Interpolate its position on the deck, including every crossfall and grade.
use super::*;
const WHITE:[u8;4]=[166,160,147,255];
const YELLOW:[u8;4]=[201,122,17,255];

fn half(p:&mut Vec<Vertex>,tmp:&mut Vec<Vertex>,sample:impl Fn(Vertex)->f32){
 if p.len()<3{return}
 tmp.clear();
 let mut a=*p.last().unwrap();
 let mut left=sample(a);
 for &b in p.iter(){
  let right=sample(b);
  if (left<0.)!=(right<0.){tmp.push(a.blend(b,left/(left-right)))}
  if right>=0.{tmp.push(b)}
  a=b;left=right
 }
 std::mem::swap(p,tmp)
}
fn stamp(s:&mut Surface,p:&[Vertex],color:[u8;4],height:f32){
 if p.len()<3{return}
 let i=s.points.len()as u32;
 let before=s.triangles.len();
 for t in 2..p.len(){
  let a=p[t-1].p.sub(p[0].p);let b=p[t].p.sub(p[0].p);
  if a.cross(b).norm()<1e-17{continue}
  s.triangles.extend([i,i+t as u32-1,i+t as u32])
 }
 if s.triangles.len()==before{return}
 for &v in p{
  s.points.push(Vertex{p:v.p.add(V::UP.scale(height)),n:v.n,color,..Default::default()})
 }
}
fn span(p:&[Vertex],axis:usize)->(f32,f32){
 p.iter().fold((f32::MAX,f32::MIN),|(a,b),v|(a.min(v.uv[axis]),b.max(v.uv[axis])))
}
fn dash(s:&mut Surface,p:&[Vertex],period:f32,size:f32,c:[u8;4],tmp:&mut Vec<Vertex>){
 if p.len()<3{return}
 let (lo,hi)=span(p,0);
 let first=((lo-size)/period).ceil() as i32;let last=((hi+size)/period).floor() as i32;
 if last.saturating_sub(first)>512{return}
 let mut item=Vec::with_capacity(12);
 for i in first..=last{
  let center=i as f32*period;
  item.clear();item.extend_from_slice(p);
  half(&mut item,tmp,|v|v.uv[0]-center+size);
  half(&mut item,tmp,|v|center+size-v.uv[0]);
  stamp(s,&item,c,0.012)
 }
}
pub(super) fn paint(layers:&mut Layers,face:&[Vertex]){
 if face.len()<3{return}
 let [kind,bits,width,_]=face[0].lamp;
 if kind<4||kind==14||kind>=16{return}
 let mut p=Vec::with_capacity(12);p.extend_from_slice(face);
 let mut tmp=Vec::with_capacity(12);
 let edge=width as f32*0.125;
 let lanes=bits&15;
 let once=bits&16!=0;
 if (4..=9).contains(&kind){
  if lanes==0||(2.*edge-0.47)/(lanes as f32)<1.98{return}
  half(&mut p,&mut tmp,|v|v.lamp[3] as f32-70.);
 }
 if p.len()<3{return}
 let marks=layers.entry(Finish::Mark).or_default();
 let (lo,hi)=span(&p,1);
 let mut segment=Vec::with_capacity(12);
 let mut stripe=|mid:f32,r:f32,c:[u8;4],repeat:Option<(f32,f32)>|{
  if hi<=mid-r||lo>=mid+r{return}
  segment.clear();segment.extend_from_slice(&p);
  half(&mut segment,&mut tmp,|v|v.uv[1]-mid+r);
  half(&mut segment,&mut tmp,|v|mid+r-v.uv[1]);
  if segment.len()<3{return}
  if let Some((step,length))=repeat{dash(marks,&segment,step,length,c,&mut tmp)}
  else{stamp(marks,&segment,c,if kind==15{0.018}else{0.01})}
 };
 match kind{
  15=>{
    let start=lo.ceil()as i32;
    for n in start.saturating_sub(1)..=(hi.ceil()as i32).min(start.saturating_add(96)){stripe(n as f32,0.215,WHITE,None)}
  }
  10=>{for sign in [-1.,1.]{stripe(sign*0.717,0.061,[102,111,112,255],None)}}
  11|12=>{
    let runway=kind==11;
    stripe(0.,if runway{0.334}else{0.116},if runway{WHITE}else{YELLOW},runway.then_some((60.,15.)));
    for sign in [-1.,1.]{stripe((edge-0.434)*sign,if runway{0.26}else{0.131},if runway{WHITE}else{YELLOW},None)}
  }
  13=>for sign in [-1.,1.]{stripe((edge-0.161)*sign,0.061,WHITE,None)},
  _=>{
   let tint=if kind==4{[99,96,88,255]}else{WHITE};
   for sign in [-1.,1.]{stripe((edge-0.23)*sign,0.069,tint,None)}
   if !once&&lanes>1{
    if kind>=6{for sign in [-1.,1.]{stripe(0.145*sign,0.066,YELLOW,None)}}
    else{stripe(0.,0.068,YELLOW,None)}
   }
   if lanes>1{
    let gap=(2.*edge-0.47)/lanes as f32;
    for n in 1..lanes{
     let y=-edge+0.235+n as f32*gap;
     if !once&&y.abs()<0.48{continue}
     let local=p.iter().all(|v|v.lamp[3]<123);
     let pattern=if kind>7{(15.,3.)}else{(6.,1.)};
     stripe(y,0.072,tint,(!local).then_some(pattern))
    }
   }
  }
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn across_slope(){
  let p=[(0.,-2.),(6.,-2.),(6.,2.),(0.,2.)].map(|(x,z)|Vertex{uv:[x,z],p:V(x,0.23*x,z),lamp:[15,0,4,0],n:V::UP,..Default::default()});
  let mut layers=Layers::new();paint(&mut layers,&p);
  let mesh=layers.get(&Finish::Mark).unwrap();
  assert!(mesh.triangles.len()>=24);
  for v in &mesh.points{
   assert!((v.p.1-v.p.0*0.23-0.018).abs()<1e-5);
   assert!((v.p.2-v.p.2.round()).abs()<=0.216)
  }
 }
}
