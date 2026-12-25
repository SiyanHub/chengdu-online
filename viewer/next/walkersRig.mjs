// Local axes are right-handed, +Z forward, metres. Both levels of detail
// share this bind pose. One row of the texture contains one complete pose.
import {Matrix4,Euler,Vector3} from 'three'
import {along} from './walkersNav.mjs'
import {traveler} from './walkersBody.mjs'

const {abs,min,max,sin,cos,sqrt,atan2,acos,PI}=Math
const clamp=(x,a=0,b=1)=>max(a,min(b,x))
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)}
export const bind=[[0,.902,0],[0,1.115,0],[0,1.49,.004]]
for(const s of [-1,1])bind.push(
 [s*.092,.902,0],[s*.092,.485,0],[s*.092,.069,0],
 [s*.19,1.397,0],[s*.19,1.093,0],[s*.19,.832,0])
bind.push([0,0,0])
const mats=bind.map(()=>new Matrix4())
const angle=new Euler(0,0,0,'YXZ'),joint=new Vector3()
export const boneCount=bind.length
function pose(k,pitch,yaw,roll,x,y,z){
 const m=mats[k],e=m.elements,[a,b,c]=bind[k]
 m.makeRotationFromEuler(angle.set(pitch,yaw,roll))
 return m.setPosition(x-e[0]*a-e[4]*b-e[8]*c,
  y-e[1]*a-e[5]*b-e[9]*c,z-e[2]*a-e[6]*b-e[10]*c)
}
function attach(k,parent,pitch,yaw,roll){
 joint.fromArray(bind[k]).applyMatrix4(mats[parent])
 pose(k,pitch,yaw,roll,joint.x,joint.y,joint.z)
}

// The stance phase subtracts the exact distance travelled. The sole stays
// planted as the hip moves over it. A smooth Hermite arc brings the other
// shoe past the ankle rather than swinging both legs through the floor.
const feet=[{},{}],sample={}
const fore=new Vector3(),bend=new Vector3(),elbow=new Vector3()
function pullCase(p,swing){
 // Pin the spinner to the pavement, solve shoulder and elbow to its
 // handle. This avoids hanging a case from a bobbing or circling wrist.
 const x=.325,z=-.084+.011*swing
 along(p.route,p.s+z*p.scale*p.dir,p.side+x*p.dir,sample)
 const y=(sample.y-p.y)/p.scale+.002
 pose(15,0,0,0,x,y,z)
 joint.fromArray(bind[12]).applyMatrix4(mats[1])
 const u=.304,v=.261,h=y+.855
 fore.set(x-joint.x,h-joint.y,z-joint.z)
 const d=min(u+v-.0001,fore.length())
 fore.normalize()
 bend.set(.43,0,-.94)
 bend.addScaledVector(fore,-bend.dot(fore)).normalize()
 const a=(d*d+u*u-v*v)/(2*d)
 elbow.copy(joint).addScaledVector(fore,a).addScaledVector(bend,sqrt(max(0,u*u-a*a)))
 pose(12,atan2(joint.z-elbow.z,joint.y-elbow.y),0,
      atan2(elbow.x-joint.x,Math.hypot(elbow.y-joint.y,elbow.z-joint.z)),joint.x,joint.y,joint.z)
 pose(13,atan2(elbow.z-z,elbow.y-h),0,atan2(x-elbow.x,Math.hypot(elbow.y-h,elbow.z-z)),elbow.x,elbow.y,elbow.z)
 pose(14,0,1.57,0,x,h,z)
}
export function shoe(f,cycle,stride,weight,s){
 const a=cycle%1,stance=.551
 const u=clamp((a-stance)/(1-stance))
 const swing=sin(PI*u)
 const fwd=stride*(stance*.5-a+smooth(u))
 f.z=weight*fwd+s*.046*(1-weight)
 f.angle=weight*(.304*smooth((a-.405)/.13)*(1-smooth(u/.61))-
                  .126*(1-smooth(a/.105)+smooth((u-.62)/.38)))
 // A rising heel pivots around the toe. A landed heel touches the opposite
 // end of that sole. The toe cannot fall below the sampled walking surface.
 f.lift=max(.155*sin(f.angle),-.064*sin(f.angle))+.086*swing*swing*weight
 return f
}
const thigh=.417,shin=.416
function leg(k,s,foot){
 joint.fromArray(bind[k]).applyMatrix4(mats[0])
 const delta=foot.z-joint.z,drop=joint.y-foot.y
 const lateral=s*.092-joint.x
 const len=min(thigh+shin-.0001,Math.hypot(delta,drop,lateral))
 const a=atan2(delta,drop),u=acos(clamp((thigh*thigh+len*len-shin*shin)/(2*thigh*len),-1,1))
 const pitch=-a-u,roll=atan2(lateral,len)
 pose(k,pitch,0,roll,joint.x,joint.y,joint.z)
 joint.fromArray(bind[k+1]).applyMatrix4(mats[k])
 // Re-aim the shin from the solved knee, including the lateral hip sway.
 pose(k+1,atan2(joint.z-foot.z,joint.y-foot.y),0,
      atan2(s*.092-joint.x,Math.hypot(joint.y-foot.y,joint.z-foot.z)),joint.x,joint.y,joint.z)
 pose(k+2,foot.angle,.058*s,0,s*.092,foot.y,foot.z)
}
export function bakePose(p,data,row){
 const w=p.motion,cycle=p.phase,beat=2*PI*cycle,t=p.age+p.seed
 const swing=cos(beat-.27)*w
 const lean=.021*sin(beat-.36)*w+.007*sin(1.72*t)*(1-w)
 const breath=.0041*sin(3*t)*(1-w)
 let hip=.896+(.025*sin(beat*2-1.68)-.005)*w+breath
 for(let n=0;n<2;n++){
  const s=2*n-1,f=shoe(feet[n],cycle+n*.5,p.stride,w,s)
  // Separate height samples, including the side-offset profile. Do not
  // reset gait phase at a waypoint, on a turn or while changing LOD.
  along(p.route,p.s+f.z*p.scale*p.dir,p.side,sample)
  const floor=(sample.y-p.y)/p.scale
  f.y=.073+floor+f.lift
  hip=min(hip,f.y+sqrt(max(.2,.822**2-f.z*f.z)))
 }
 const raise=smooth((2.92-p.greet)/.48)*smooth(p.greet/.55)
 const nod=raise*sin((2.92-p.greet)*6.22)*.046
 const turn=.103*swing+.025*sin(1.22*t)*(1-w)
 pose(0,0,-.055*swing,.036*sin(beat)*w,lean,hip,0)
 attach(1,0,.026+.034*w+.005*sin(t*3),turn,-lean*.71)
 attach(2,1,.028+nod+p.pitch,p.look+turn*.53,-.014*sin(beat)*w)
 for(let n=0;n<2;n++){
  const k=3+n*6,s=2*n-1,wave=n?0:raise
  leg(k,s,feet[n])
  if(n&&p.style===traveler){pullCase(p,swing);continue}
  // The right hand is free to wave. The opposite arm and shoulder retain
  // their swing. The cuff follows the wrist when the elbow bends.
  const upper=.055-.369*swing*s
  const angle=upper*(1-wave)-1.065*wave
  const spread=.13+.023*w+.012*sin(t*2.3)
  attach(k+3,1,angle,turn,s*(spread+.524*wave))
  attach(k+4,k+3,(upper-.244-.202*w)*(1-wave)-2.732*wave,turn,
         s*(.056*(1-wave)+(.24+.227*sin(11.34*t))*wave))
  attach(k+5,k+4,(upper-.268-.178*w)*(1-wave)-2.966*wave,turn+s*(1.18-1.08*wave),
         s*(.065+(.104+.312*sin(11.34*t-.4))*wave))
 }
 for(let k=0;k<boneCount;k++)mats[k].toArray(data,row+k*16)
 return feet
}
