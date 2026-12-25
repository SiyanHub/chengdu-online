// Ordinary local servers can run without Wasm. Keep the fallback equivalent
// to src/drive.rs, including the pause between braking and selecting reverse.
const {abs,min,max,sign}=Math
export function compatMotion(dt,v,rack,hold,pedal,turn,hand,road,grade,base){
 const speed=abs(v),braking=hand||pedal*v<0,cap=pedal<0?7:road?32:10
 let next=v
 hold=max(0,hold-dt)
 const drag=.57+speed*(.021+.00335*speed)+(road?0:1.14)
 if(braking){
  next=max(0,speed-dt*(drag+(hand?12.2:9.5*abs(pedal))))*sign(v)
  if(!next&&speed>0)hold=hand?0:.22
 }else if(pedal&&hold<=0){
  const motor=(pedal<0?4.25:6.14)*(1-.29*min(speed/cap,1)**2)
  const a=abs(pedal)*motor-drag-9.81*grade*sign(pedal)
  next=min(speed>cap?speed-5.5*dt:cap,max(0,speed+dt*a))*sign(pedal)
 }else if(speed>0)next=max(0,speed-dt*max(.19,drag+9.81*grade*sign(v)))*sign(v)
 const travel=(next+v)*.5*dt,limit=.61/(1+.0195*speed*speed)
 rack+=(turn*limit-rack)*(1-Math.exp(-(turn===0||turn*rack<0?11:6)*dt))
 const bound=(road?8.65:5.3)/max(1,speed*speed)
 const curve=min(bound,max(-bound,Math.tan(rack)/base))
 const slip=Math.atan(curve*base*.51)
 return [next,rack,hold,travel,travel*curve*Math.cos(slip),slip,next*next*curve,+braking]
}
export function driveStep(api,dt,car,pedal,turn,hand){
 const {speed,rack,hold,road,pitch,lengthScale}=car
 const base=2.785*lengthScale
 if(!api?.cd_drive)return compatMotion(dt,speed,rack,hold,pedal,turn,hand,road,pitch,base)
 const at=api.cd_drive(dt,speed,rack,hold,pedal,turn,+hand,+road,pitch,base)
 // Consume this view before the next call that may grow the Wasm memory.
 return new Float64Array(api.memory.buffer,at,8)
}
