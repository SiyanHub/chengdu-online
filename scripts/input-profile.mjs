import {openBrowser,setup,app,ready} from "./shots.mjs"
import fs from "node:fs"
const b=await openBrowser()
const wait=t=>new Promise(r=>setTimeout(r,t))
try{
 const W=+(process.env.W||1440),H=+(process.env.H||820),p=await setup(b,W,H),m=p.mouse
 await p.goto(app+"?qa=1&spot="+(process.env.SPOT||'0'))
 await ready(p,200)
 let samples={},info=await p.evaluate(()=>cityQA.report)
 await p.evaluate(()=>{
  let last=performance.now();window.timeList=[];window.marks=[];
  function snap(t){const n=performance.now();if(window.sampling)timeList.push([n-last,...cityQA.camera.position.toArray()]);last=n;requestAnimationFrame(snap)}
  requestAnimationFrame(snap)
 })
 const read=()=>p.evaluate(()=>({eye:cityQA.camera.position.toArray(),view:cityQA.view,lock:!!document.pointerLockElement}))
 const section=async(label,act)=>{
  const begin=await read();await p.evaluate(()=>{timeList.length=0;window.sampling=true})
  await act()
  const end=await read(),v=await p.evaluate(()=>{window.sampling=false;return timeList})
  const times=v.map(x=>x[0]).sort((a,b)=>a-b)
  const q=x=>+(times[Math.floor((times.length-1)*x)]||0).toFixed(1)
  const t=times.reduce((a,b)=>a+b,0)
  const dx=end.eye.map((v,i)=>+(v-begin.eye[i]).toFixed(3))
  const z={label,dx,frames:v.length,fps:+(v.length*1000/t).toFixed(2),ms:[q(.5),q(.9),q(1)],rotation:end.view.slice(3,5).map(x=>+x.toFixed(2)),lock:end.lock}
  console.log(z);samples[label]={z,begin,end,v}
 }
 await m.move(W*.5,H*.5)
 await section('right',async()=>{
  await m.down({button:'right'})
  for(let i=1;i<=25;i++){await m.move(W*.5+6*i,H*.5-2*i);await wait(11)}
  await m.up({button:'right'})
  await wait(83)
 })
 await section('w',async()=>{await p.keyboard.down('w');await wait(1300);await p.keyboard.up('w');await wait(90)})
 await section('e',async()=>{await p.keyboard.down('e');await wait(750);await p.keyboard.up('e');await wait(50)})
 await section('wheel',async()=>{for(let i=0;i<6;i++){await m.wheel(0,-100);await wait(80)}await wait(450)})
 const perf={info,samples,errors:p.errors}
 fs.writeFileSync('checks/v2/'+process.argv[2]+'.json',JSON.stringify(perf))
}finally{await b.close()}