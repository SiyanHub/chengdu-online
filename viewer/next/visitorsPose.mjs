// Runtime art direction for the shared rig. The gait and each shoe still
// use walkersRig. Both hands solve to the same accessory transform during
// a photo, so looking up and aiming cannot tear the sleeves from the body.
import {Matrix4,Vector3,Quaternion,Euler} from 'three'
import {bind} from './walkersRig.mjs'

const {sin,cos,max,min,PI,sqrt}=Math
const down=new Vector3(0,-1,0),aim=new Vector3(),pivot=new Vector3()
const root=new Matrix4(),prop=new Matrix4(),out=new Matrix4(),angles=new Euler(0,0,0,'YXZ')
const roll=new Quaternion(),twist=new Quaternion()
const wrist=new Vector3(),shoulder=new Vector3(),elbow=new Vector3()
const reach=new Vector3(),pole=new Vector3(),lower=new Vector3()
const u=.304,v=.261
function part(raw,row,k,direction,center,turn=0){
 const q=roll.setFromUnitVectors(down,direction.normalize())
 if(turn)q.multiply(twist.setFromAxisAngle(down,turn))
 out.makeRotationFromQuaternion(q)
 pivot.fromArray(bind[k]).applyQuaternion(q)
 out.setPosition(center.x-pivot.x,center.y-pivot.y,center.z-pivot.z)
 out.toArray(raw,row+k*16)
}
// Hand contact is the palm centre, 64 mm from the wrist in bind pose.
// Elbows bend to a side pole, retaining humerus and forearm lengths.
function hand(raw,row,s,x,y,z,dx,dy,dz,tw=0,bend=.82){
 const k=s<0?6:12
 shoulder.fromArray(bind[k]).applyMatrix4(root)
 aim.set(dx,dy,dz).normalize()
 wrist.set(x,y,z).applyMatrix4(prop).addScaledVector(aim,-.064)
 reach.subVectors(wrist,shoulder)
 const d=max(.088,min(u+v-.002,reach.length()))
 reach.normalize()
 wrist.copy(shoulder).addScaledVector(reach,d)
 pole.set(s*bend,-.84,-.71)
 pole.addScaledVector(reach,-pole.dot(reach)).normalize()
 const r=(u*u+d*d-v*v)/(2*d)
 elbow.copy(shoulder).addScaledVector(reach,r).addScaledVector(pole,sqrt(max(0,u*u-r*r)))
 part(raw,row,k,lower.subVectors(elbow,shoulder),shoulder)
 part(raw,row,k+1,lower.subVectors(wrist,elbow),elbow)
 part(raw,row,k+2,aim,wrist,tw)
}
const smooth=x=>{x=max(0,min(1,x));return x*x*(3-2*x)}
const lift=(t,n)=>smooth((t%n-.08*n)/(.16*n))*smooth((.81*n-t%n)/(.13*n))
export function attention(p,dt){
 const t=p.age+p.seed,f=1-p.motion
 let power=0,look=.29*sin(.67*t)+.103*cos(1.76*t),pitch=.016*sin(2.217*t)
 switch(p.style){
 case 0:
  power=lift(t,8.74)*f
  pitch=-.036-.082*power+.05*sin(t*.52)
  look*=1-.893*power
  break
 case 1:
  power=lift(t,9.56)*(.86+.14*f)
  pitch=.063+power*.321+.018*sin(2.15*t)
  look*=1-.93*power
  break
 case 2:
  power=lift(t,7.5)
  pitch=.167*(1-power)+.024*sin(t*5.11)
  look=.18*sin(t*1.329)+.216*cos(t*.636)
  break
 case 3:
  power=.33+.64*lift(t,6.36)
  pitch=.029+.036*sin(t*2.93)
  break
 case 5:
  look+=.248*cos(t*.378)
  pitch=-.085+.09*sin(t*.733)
  break
 case 6:
  power=lift(t,6.93)*f
  look=.097*sin(t*1.625)
  pitch=.087*cos(4.825*t)*power-.027
  break
 }
 const d=1-Math.exp(-5.61*dt)
 p.power+=(power-p.power)*d
 p.look+=(look+(p.glance||0)*(1-power)-p.look)*d
 p.pitch+=(pitch-p.pitch)*d
}
export function gesture(raw,row,p){
 root.fromArray(raw,row+16)
 const t=p.age+p.seed,f=p.power,s=sin(1.48*t),c=cos(1.96*t)
 const breath=root.elements[13]+root.elements[5]*1.34-1.34
 const tool=(x,y,z,rx=0,ry=0,rz=0)=>{
  prop.makeRotationFromEuler(angles.set(rx,ry,rz)).setPosition(x,y,z)
  prop.toArray(raw,row+15*16)
 }
 switch(p.style){
 case 0:{
  const h=1.104+.455*f+.017*c+breath*.52
  tool(-.026+.016*s,h,.236+.053*sin(f*PI)-.029*f,-.046-.113*f,.043*s,.038*c)
  for(const side of [-1,1])hand(raw,row,side,side*.083,-.012,.002,-side*.182,.742,.52,-.82*side,.643)
  break
 }
 case 1:{
  const y=1.087+.171*f+.02*s
  tool(.07-.059*f,y,.296+.05*f,-.484+.113*f,-.124+.097*f,.06*c)
  hand(raw,row,1,.036,-.021,-.004,-.43,.574,.63,.882)
  const slide=sin(t*5.7)
  hand(raw,row,-1,-.088+.048*f,-.073+.067*f+.023*slide,-.036,.66,.36,.23,-1.018,.471)
  break
 }
 case 2:{
  tool(.094+.017*s,1.089+.067*f+breath*.71,.288+.044*f,0,.058*s,.003*c)
  hand(raw,row,1,.036,-.04,-.032,-.32,.167,.902,1.36)
  hand(raw,row,-1,-.201-.16*f,.089+.16*f+.043*s,-.006+.057*c,.357,.354+.269*f,.768,-1.31,.542)
  break
 }
 case 3:{
  const wave=sin(5.29*t)*f
  tool(-.147-.021*s,1.088+.089*f+breath*.41,.307-.017*wave,-.183+.383*wave,.125+.135*s,.2+.069*c)
  hand(raw,row,-1,.006,.032,-.014,.183,.204,.817,-.921,.558)
  break
 }
 case 5:{
  // Rotate the bag independently about its rope handles. Walking changes
  // the pendulum amplitude, never the position of the grip in the hand.
  root.fromArray(raw,row+8*16)
  pivot.set(-.19,.767,0).applyMatrix4(root)
  tool(pivot.x,pivot.y,pivot.z,-.122*p.motion*sin(p.phase*PI*2-.631),1.514+.14*s,-.137)
  break
 }
 case 6:{
  tool(0,0,0)
  hand(raw,row,-1,-.188-.106*f,1.002+f*(.233+.106*s),.169+.138*f,-.118,.057+.231*f,.811,-1.173,.413)
  hand(raw,row,1,.167+.023*c,1.028+.086*cos(t*2.35),.182,-.753,-.217,.261,.783,.375)
  break
 }
 }
}
