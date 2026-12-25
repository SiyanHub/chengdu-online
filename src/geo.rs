//! Local east/north in metres. Transverse Mercator on WGS84 at unit scale.
use std::f64::consts::PI;

pub const ORIGIN:[f64;2] = [104.063299,30.659797];
const RAD:f64=PI/180.;
const A:f64=6378137.;
const F:f64=1./298.257223563;
const E:f64=F*(2.-F);
const E2:f64=E*E;
const E3:f64=E2*E;
const EP:f64=E/(1.-E);

fn meridian(t:f64)->f64 {
 A*((1.-E/4.-3.*E2/64.-5.*E3/256.)*t
   -(3.*E/8.+3.*E2/32.+45.*E3/1024.)*(2.*t).sin()
   +(15.*E2/256.+45.*E3/1024.)*(4.*t).sin()
   -35.*E3/3072.*(6.*t).sin())
}
pub fn forward(lon:f64,lat:f64,origin:[f64;2])->[f64;2]{
 let p=lat*RAD;
 let (sn,cs)=p.sin_cos();
 let k=(lon-origin[0])*RAD*cs;
 let n=A/(1.-E*sn*sn).sqrt();
 let tan=p.tan();
 let t=tan*tan;
 let c=EP*cs*cs;
 [n*(k+(1.-t+c)*k.powi(3)/6.+(5.-18.*t+t*t+72.*c-58.*EP)*k.powi(5)/120.),
  meridian(p)-meridian(origin[1]*RAD)+n*tan*(k*k/2.+(5.-t+9.*c+4.*c*c)*k.powi(4)/24.+(61.-58.*t+t*t+600.*c-330.*EP)*k.powi(6)/720.)]
}
pub fn inverse(x:f64,y:f64,origin:[f64;2])->[f64;2]{
 let [mut lon,mut lat]=origin;
 for _ in 0..6{
  let [a,b]=forward(lon,lat,origin);
  lon+=(x-a)/(111320.*(lat*RAD).cos());
  lat+=(y-b)/110900.;
 }
 [lon,lat]
}
#[derive(Default)]
pub struct Relief{
 left:f64,north:f64,spacing:f64,cols:usize,rows:usize,quant:f64,samples:Vec<i16>
}
impl Relief{
 pub fn new(left:f64,north:f64,spacing:f64,cols:usize,rows:usize,quant:f64,bytes:&[u8])->Option<Self>{
  if cols<2 || rows<2 || spacing<=0. || quant<=0. || cols.checked_mul(rows)?.checked_mul(2)?!=bytes.len() || ![left,north,spacing,quant].iter().all(|n|n.is_finite()){return None;}
  let samples=bytes.chunks_exact(2).map(|it|i16::from_le_bytes([it[0],it[1]])).collect();
  Some(Self{left,north,spacing,cols,rows,quant,samples})
 }
 /// Bilinear approximation for the camera. Surveyed heights retain their source data.
 pub fn at(&self,x:f64,n:f64)->f64{
  if self.samples.is_empty()||!x.is_finite()||!n.is_finite(){return f64::NAN}
  let x=((x-self.left)/self.spacing).clamp(0.,self.cols as f64-1.01);
  let y=((self.north-n)/self.spacing).clamp(0.,self.rows as f64-1.01);
  let i=(x as usize)+(y as usize)*self.cols;
  let (u,v)=(x.fract(),y.fract());
  let mix=|i:usize|self.samples[i] as f64*(1.-u)+self.samples[i+1] as f64*u;
  (mix(i)*(1.-v)+mix(i+self.cols)*v)/self.quant
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn control_points(){
  // Independent EPSG:4326 to local coordinates from PROJ at the city centre and edges.
  for (lon,lat,e,n) in [
   (ORIGIN[0],ORIGIN[1],0.,0.),
   (104.0804,30.6554,1639.061891545548,-487.342525459534),
   (103.1994,30.6199,-82832.997294832,-4105.0284645404),
   (104.92,30.19,82503.507598599,-51771.337430469),
   (103.595,30.89,-44776.044299057,25615.539161259)]{
    let [x,y]=forward(lon,lat,ORIGIN);
    assert!((x-e).hypot(y-n)<0.0001,"project {lon}: {x}, {y}");
    let [a,b]=inverse(e,n,ORIGIN);
    assert!((a-lon).hypot(b-lat)<1e-9);
  }
 }
 #[test]fn relief(){
  let r=Relief::new(0.,10.,10.,2,2,5.,&[0,0,50,0,100,0,150,0]).unwrap();
  assert_eq!(r.at(5.,5.),15.);
  assert_eq!(r.at(-5.,15.),0.);
  assert!(r.at(f64::NAN,1.).is_nan());
  assert!(Relief::new(0.,0.,1.,10,1,5.,&[]).is_none());
 }
}