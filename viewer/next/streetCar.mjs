// Shared by the city road index and the standalone district maps.
// The live drive world has the final say on lane support and door clearance.
import {DriveWorld} from './driveWorld.mjs'
import {roadCar} from './driveFleet.mjs'
const {min,max,abs,hypot,atan2,cos,sin}=Math
const clamp=(v,a,b)=>min(b,max(a,v))

export function boardAtRoad(play,prefer,heightAt){
 const {drive,foot,host:h}=play
 const world=new DriveWorld(h)
 const {x,z}=foot.eye,y=foot.floor
 const start=heightAt(prefer.x,prefer.n)+prefer.deck
 const edge=hypot(prefer.x-x,prefer.n+z)
 if(edge>12||abs(start-y)>2){
  h.flash('落点与道路之间有遮挡，已移到空地。可到路边按 V 叫车',3800)
  return false
 }
 world.refresh(x,z,y,true)
 const road=world.roadAt(prefer.x,-prefer.n,start,prefer.axis??prefer.heading)
 const seed=.74231
 if(road){
  const {half,a,b,one,lanes}=road
  const dir=one||((a*sin(foot.yaw)-b*cos(foot.yaw))>=0?1:-1)
  const w=(2*half-.47)/lanes
  // Right-hand traffic. Choose the lane with the least conflict, verify
  // wheel support, body clearance and at least one usable door.
  for(const s of one?[one]:[dir,-dir]){
   const inner=one?(lanes%2?0:-.5*w):lanes<=1?0:lanes%2?w:.5*w
   const outer=lanes<=1?0:half-.235-w*.5
   for(const shift of new Set([inner,outer])){
    const lateral=s*clamp(shift,1.3-half,half-1.3)
    for(const step of [0,3,-3,6,-6,9,-9,12,-12]){
     const px=road.x+a*s*step-b*lateral,pz=road.z+b*s*step+a*lateral
     const car=roadCar('street-start',px,heightAt(px,-pz)+prefer.deck,pz,atan2(b*s,a*s),seed)
     if(hypot(px-x,pz-z)>15||!world.settle(car,true)||car.ground!==5)continue
     const door=world.door(car)
     if(!door)continue
     drive.garage.park(car)
     h.streets.refreshCars(h.aim,h.camera)
     foot.eye.set(door.x,foot.eye.y-foot.floor+door.y,door.z)
     foot.floor=door.y
     foot.yaw=atan2(car.x-door.x,door.z-car.z)
     foot.build(door.x,door.z);foot.face()
     if(drive.use({key:car.key})){
      play.update()
      return true
     }
     // If the final live check fails, leave a usable parked car and feet.
     h.flash('车辆已停在路边，走到车门附近按 F 上车')
     return false
    }
   }
  }
 }
 if(drive.call()&&drive.use()){play.update();return true}
 h.flash('此处车道被占用。已在街道落地，靠近路边可按 V 叫车',3600)
 play.update()
 return false
}
