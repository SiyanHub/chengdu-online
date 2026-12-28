// Estimated game clearance on the cycle bridge over Shangnan Street.
// OSM w837197348 and w837197350 meet at the same horizontal point but
// the generic ramps used different levels there. Work on the in-memory
// meshes before the walk/collision caches. Never change the source tiles.
// Each row gives left and right x,z, the old deck level and the new one.
const main=[
 [-198.368,544.890,-199.682,547.135,.804,.804],
 [-192.555,548.072,-193.803,550.353,.191,.915],
 [-186.708,551.271,-187.956,553.552,-.260,1.056],
 [-180.861,554.471,-182.110,556.752,-.694,1.164],
 [-175.015,557.671,-176.263,559.951,-1.129,1.191],
 [-170.087,560.400,-169.498,563.621,-1.574,1.194],
 [-166.831,556.553,-164.971,558.378,-2.108,.595],
 [-162.934,553.083,-161.372,555.173,-2.549,-.363],
 [-157.680,549.817,-156.390,552.076,-2.977,-1.697],
 [-152.695,547.209,-151.752,549.651,-3.292,-2.875],
 [-147.747,545.921,-147.249,548.478,-3.546,-3.546]
]
const branch=[
 [-168.666,562.661,-170.918,561.361,-3.807,1.194],
 [-171.676,567.873,-173.928,566.573,-1.564,1.023],
 [-174.686,573.086,-176.938,571.786,.858,.858]
]
const rows=[...main,...branch].filter(r=>r[4]!==r[5])
const {abs,min,hypot}=Math
function adjust(geometry,concrete){
 if(!geometry||geometry.userData.shangnanClearance)return false
 const {position,lane}=geometry.attributes
 if(!position||!concrete&&!lane)return false
 const p=position.array,hits=[]
 for(let i=0;i<p.length;i+=3){
  if(p[i]<-195||p[i]>-150||p[i+2]<544||p[i+2]>570)continue
  if(!concrete&&(lane.array[4*i/3]!==13||lane.array[4*i/3+1]!==33))continue
  for(const r of rows){
   if(hypot(r[0]-p[i],r[1]-p[i+2])>.004&&hypot(r[2]-p[i],r[3]-p[i+2])>.004)continue
   const drop=r[4]-p[i+1]
   if(concrete?min(abs(drop-.058),abs(drop-.816))>.005:abs(drop)>.005)continue
   hits.push([i+1,concrete?r[5]-drop:r[5]])
   break
  }
 }
 // Abort rather than partially changing a future geometry revision.
 if(hits.length!==rows.length*(concrete?8:2))return false
 for(const [i,y] of hits)p[i]=y
 position.needsUpdate=true
 geometry.userData.shangnanClearance=true
 geometry.computeBoundingSphere()
 if(geometry.boundingBox)geometry.computeBoundingBox()
 return true
}

// On the lower Nanmen Bridge a deck and the wider ground ribbon share
// one centreline node. The oblique end caps overlapped on one side and
// the ground dropped up to 0.59 m. Keep the deck and its rails fixed and
// meet its end plane at the original signed UV offsets. This layout
// signature applies solely to the current local tile, before spatial caches.
function nanmen(geometry){
 if(!geometry||geometry.userData.nanmenJoint)return false
 const {position,uv,lane}=geometry.attributes
 if(!position||!uv||!lane||position.count<73364)return false
 const p=position.array,l=lane.array,u=uv.array
 const matches=(i,x,y,z,v,flags)=>l[i*4]===6&&l[i*4+1]===flags&&l[i*4+2]===30&&
  abs(p[i*3]-x)<.002&&abs(p[i*3+1]-y)<.002&&abs(p[i*3+2]-z)<.002&&abs(u[i*2+1]-v)<.002
 if(!matches(73223,-513.580,-6.863,1123.132,-4.815,146)||
    !matches(73224,-509.969,-7.197,1126.317,0,146)||
    !matches(73225,-506.358,-7.509,1129.503,4.815,146)||
    !matches(73362,-513.300,-6.921,1124.594,-3.75,50)||
    !matches(73363,-506.639,-6.921,1128.041,3.75,50))return false
 for(let i=73223;i<=73225;i++)for(let k=0;k<3;k++){
  const a=p[73362*3+k],b=p[73363*3+k]
  p[3*i+k]=(a+b)*.5+(b-a)*u[2*i+1]/7.5
 }
 position.needsUpdate=true
 geometry.userData.nanmenJoint=true
 geometry.computeBoundingSphere()
 if(geometry.boundingBox)geometry.computeBoundingBox()
 return true
}

function rails(props){
 const edits=[]
 for(let i=0;i<props.length;i+=8){
  const x=props[i],z=props[i+2],kind=props[i+4]
  if(x< -202||x> -146||z<543||z>575)continue
  if(kind===6&&hypot(x+172.291,z-560.643)<.01&&abs(props[i+5]-2.802)<.01){
   // The generated support in the traffic lane has no surveyed location.
   edits.push([i+4,0])
   continue
  }
  if(kind!==5||props[i+7]!==13)continue
  for(const chain of [main,branch]){
   for(let j=1;j<chain.length;j++){
    const a=chain[j-1],b=chain[j]
    const cx=(a[0]+a[2]+b[0]+b[2])*.25,cz=(a[1]+a[3]+b[1]+b[3])*.25
    if(hypot(x-cx,z-cz)>1.24||abs(props[i+1]-(a[4]+b[4])*.5)>.006)continue
    edits.push([i+1,(a[5]+b[5])*.5],[i+5,b[5]-a[5]])
   }
  }
 }
 return edits
}
export function alignStreet(key,group){
 if(key!=='0_0')return false
 const geometry=group.children[0]?.geometry
 const joint=nanmen(geometry)
 const props=group.userData.props
 if(!props)return joint
 const edits=rails(props)
 if(edits.length!==49||!adjust(geometry,false))return joint
 for(const [i,v]of edits)props[i]=v
 return true
}
export function alignGround(key,group){
 return key==='0_0'&&adjust(group.children.find(m=>m.name==='Decks')?.geometry,true)
}
