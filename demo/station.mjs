// Local stage coordinates across and along the platforms (x, s), height h.
// The chapter owns its scenery and train profile, sharing only the ride logic.
import {StationRide} from '../viewer/next/eastRide.mjs'
import {tracks,place,readTrain,yardOnly} from './stationRails.mjs'
import {neighborhood,roads} from './stationStreet.mjs'

function walk(x,s,h,yaw,tilt,fov){
 const eye=place(x,s,h)
 return [eye.x,-eye.z,yaw,tilt,h,fov]
}
function view(eye,focus,fov){
 const target=place(...focus),d=place(...eye).sub(target)
 const deg=180/Math.PI
 return [target.x,-target.z,d.length(),Math.atan2(d.x,d.z)*deg,Math.asin(d.y/d.length())*deg,target.y,fov]
}

const gate=walk(26.93,-42.5,17.1,202.22,15,71)
const spots=[
 ['东站西广场','West plaza','day',view([-389,-56,42],[-142,0,27],46),walk(-350,0,7.12,112.22,8,55)],
 ['候车大厅','Departure hall','day',view([-69,-18,18.74],[35,-40,32],61),walk(-69,-18,17.1,124.22,7,61)],
 ['B15 检票口','Gate B15','day',view([25,-39,18.85],[25.9,-48.14,20.41],58),gate],
 ['南侧站台','South platforms','gold',view([48,-342,13.6],[36,-307,11.7],49),walk(0,-102.89,10.71,22.22,11,64)],
 ['东广场夜色','East plaza','night',view([311,0,18.18],[143,0,38],58),walk(311,0,16.54,292.22,7,74)],
 ['飞檐与铁道','Roof and rails','day',view([-210,-332,285],[10,-12,23],57),walk(-315,.5,6.78,112.22,8,64)]
]

export const station={
 id:'east',title:'东站发车',art:['east'],spots,roads,waterAt:yardOnly,
 bounds:[-580,580,-670,670],focus:[0,0,620,28,40,17,62],
 build(context){neighborhood(context);tracks(context)},
 attach(host){
  host.railJourney={id:'rail',mark:'旅',title:'东站发车',place:'成都东站',icon:'rail',hour:'day',pose:gate,
   hint:'从 B15 检票',desc:'走到黄线内，等列车进站',range:10}
  host.rail=new StationRide(host,place,readTrain)
 }
}
