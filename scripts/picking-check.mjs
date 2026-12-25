import fs from 'node:fs'
import {app,setup,openBrowser,ready,target} from './shots.mjs'
const browser=await openBrowser()
try{
 const page=await setup(browser,1280,800)
 await page.goto(app+'?qa&aa=1&spot=0')
 const result=[]
 for(let i of [0,1,5,60,20]){
  if(i)await page.evaluate(i=>cityQA.visit(i,0),i)
  await ready(page,150)
  const rec=await page.evaluate(()=>{
   const {camera,tiles,ctr}=cityQA
   const quick=[],ref=[],wrong=[],details=[]
   let boxes=0;for(const t of tiles.tiles.values())boxes+=t.blocks?.children[0].geometry.userData.picking?.length/6||0
   const cmp=(x,y,k)=>{
    ctr.cast(x,y)
    const a=performance.now()
    const hit=tiles.intersect(ctr.ray,false)
    const b=performance.now()
    if(k%5===1){
     const alt=tiles.intersect(ctr.ray,false,{reference:true})
     const c=performance.now()
     ref.push(c-b)
     if(!!hit!==!!alt||hit&&Math.abs(hit.distance-alt.distance)>.001)
      wrong.push([x,y,hit?.object.name,alt?.object.name,hit?.distance,alt?.distance])
     if(hit)details.push([x,y,hit.object.name,hit.object.userData.rows?.find(q=>q[0]>hit.faceIndex)?.[1],+hit.distance.toFixed(2)])
    }
    quick.push(b-a)
   }
   for(let j=0;j<65;j++)cmp(69+(j*397)%1140,140+(j*291)%630,j)
   for(let x of [380,640,890])cmp(x,400,1)
   function ranges(arr){arr.sort((a,b)=>a-b);return [.1,.5,.9,1].map(f=>+arr[Math.floor((arr.length-1)*f)].toFixed(2))}
   return {boxes,fast:ranges(quick),reference:ranges(ref),wrong,details}
  })
  result.push({i,...rec})
  console.log(i,rec.boxes,rec.fast,rec.reference,rec.wrong.length)
 }
 fs.writeFileSync(target+'/picking.json',JSON.stringify({errors:page.errors,result},null,2))
 if(result.some(s=>s.wrong.length)||page.errors.length)process.exitCode=1
}finally{await browser.close()}