//! Local driving challenges. Ordered checkpoints in the metric city coordinates.
//! This is a game within the model, never a navigation service.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Gate {
    pub east: f64,
    pub north: f64,
    pub radius: f64,
}
impl Gate {
    fn distance(&self, a: [f64; 2]) -> f64 {
        (self.east - a[0]).hypot(self.north - a[1])
    }
    fn between(&self, a: [f64; 2], b: [f64; 2]) -> f64 {
        let u = b[0] - a[0];
        let v = b[1] - a[1];
        let t = (((self.east-a[0])*u + (self.north-a[1])*v)
                / (u*u+v*v).max(1e-16)).clamp(0.,1.);
        self.distance([a[0]+t*u,a[1]+t*v])
    }
}

#[derive(Default, Clone, Copy, Debug)]
pub struct Run {
    pub next: usize,
    pub stopped: f64,
    pub off_route: bool,
    pub destination_distance: f64,
    pub guide_distance: f64,
    pub travelled: f64,
    pub elapsed: f64,
}
pub const PARK_SECONDS: f64 = 0.95;
pub const MAX_PARK_KMH: f64 = 1.5;
impl Run {
    pub fn step(&mut self, gates:&[Gate], prev:[f64;2], cur:[f64;2], kmh:f64, dt:f64){
        if self.next>=gates.len() || gates.len()<2 || !kmh.is_finite()
            || !dt.is_finite() || prev.iter().chain(cur.iter()).any(|v|!v.is_finite()) {
            return
        }
        let dt=dt.clamp(0.,0.12);
        let len=(prev[0]-cur[0]).hypot(prev[1]-cur[1]);
        // No progress for a discontinuity, map jump or transfer to another car.
        if len>0.72+42.*dt {
            self.stopped=0.;
            self.off_route=true;
            return
        }
        let last=gates.len()-1;
        if self.next==0 && gates[0].distance(prev)>gates[0].radius && gates[0].distance(cur)>gates[0].radius{
            self.off_route=true;
            self.guide_distance=gates[0].distance(cur);
            return
        }
        self.travelled+=len;
        if self.travelled>0.075 {self.elapsed+=dt}
        if self.next<last && gates[self.next].between(prev,cur)<=gates[self.next].radius {
            self.next+=1;
        }
        let gate=gates[self.next];
        let start=gates[self.next.saturating_sub(1)];
        self.guide_distance=gate.distance(cur);
        self.destination_distance=gates[last].distance(cur);
        self.off_route=(Gate{east:cur[0],north:cur[1],radius:0.})
            .between([start.east,start.north],[gate.east,gate.north])>gate.radius+7.4;
        if self.next==last && self.guide_distance<=gate.radius && kmh.abs()<=MAX_PARK_KMH {
            self.stopped+=dt;
            if self.stopped>=PARK_SECONDS { self.next+=1; }
        }else{ self.stopped=0.; }
    }
    pub fn export(&self)->[f64;7]{
        [self.next as f64,self.stopped,if self.off_route{1.}else{0.},self.destination_distance,self.guide_distance,self.travelled,self.elapsed]
    }
}
#[cfg(target_arch="wasm32")]
mod web {
 use super::*;
 use std::cell::RefCell;
 #[derive(Default)]
 struct Route{gates:Vec<Gate>,state:Run,output:[f64;7]}
 thread_local!{static LOCAL:RefCell<Route>=RefCell::default();}
 #[unsafe(no_mangle)]
 pub extern "C" fn cd_ride_clear(){LOCAL.with_borrow_mut(|r|*r=Route::default());}
 #[unsafe(no_mangle)]
 pub extern "C" fn cd_ride_gate(x:f64,n:f64,radius:f64)->usize{
   LOCAL.with_borrow_mut(|r|{
     if !x.is_finite()||!n.is_finite()||!(0.25..=100.).contains(&radius)||r.gates.len()>=500 {return 0}
     r.gates.push(Gate{east:x,north:n,radius});r.gates.len()
   })
 }
 #[unsafe(no_mangle)]
 pub extern "C" fn cd_ride_step(x0:f64,n0:f64,x1:f64,n1:f64,kmh:f64,dt:f64)->*const f64{
  LOCAL.with_borrow_mut(|r|{
   r.state.step(&r.gates,[x0,n0],[x1,n1],kmh,dt);r.output=r.state.export();r.output.as_ptr()
  })
 }
}
#[cfg(test)]
mod tests{
 use super::*;
 const TEST:[Gate;3]=[Gate{east:0.,north:0.,radius:1.},Gate{east:3.,north:0.,radius:0.55},Gate{east:5.,north:0.,radius:1.}];
 #[test]
 fn continuous_and_stopped(){
  let mut r=Run::default();
  for i in 0..3{
    r.step(&TEST,[i as f64*2.,0.],[i as f64*2.+2.,0.],60.,0.1);
  }
  assert_eq!(r.next,2);
  assert_eq!(r.stopped,0.);
  for _ in 0..7{r.step(&TEST,[6.,0.],[6.,0.],0.,0.1)}
  assert_eq!(r.next,2);
  r.step(&TEST,[6.,0.],[6.,0.],2.,0.1);
  assert_eq!(r.stopped,0.);
  for _ in 0..10{r.step(&TEST,[6.,0.],[6.,0.],0.,0.1)}
  assert_eq!(r.next,3)
 }
 #[test]
 fn missed_corner_and_restart(){
  let mut r=Run::default();
  r.step(&TEST,[0.,0.],[0.,0.],0.,0.1);
  for i in 0..5{
    r.step(&TEST,[i as f64,2.],[(i+1)as f64,2.],32.,0.1);
  }
  assert_eq!(r.next,1);
  r.step(&TEST,[5.,0.],[0.,0.],0.,0.01);
  assert!(r.off_route);
  assert_eq!(r.next,1);
  for _ in 0..15{r.step(&TEST,[5.,0.],[5.,0.],0.,0.1)}
  assert_eq!(r.next,1);
 }
}