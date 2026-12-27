// Short visits use only the model already in memory. Coordinates of the
// templates follow the building scripts, in east/north metres. Nothing here
// replaces a street, supplies a new floor or asserts a real-world itinerary.
import {pickChunk,prepare} from './walknet.mjs'

import {arcade,gateX,gateZ} from './walkerFrame.mjs'
const {abs,min,max,sin,cos}=Math
const radians=Math.PI/180
const overlaps=(x,z,r,a,b,u,v)=>x+r>=min(a,u)&&x-r<=max(a,u)&&z+r>=min(b,v)&&z-r<=max(b,v)

// Wide and narrow alleys follow the fitted flagstone axes in kuan_lanes.py.
// Use the same slab offsets where a mapped centreline is against a doorway.
const alleys=[
 [[-400,.38],[-393,1.03],[-385,2.01],[-371,3.08],[-366,3.59],[-322,5.2],[-310,3.83],[-168,2.01],[-162,2.13],[-139,1.64],[-86,1.01],[-75,.43],[-63,.22],[-38,-.18],[-15,-.74],[-7,-.62],[0,0]],
 [[-378,-68.42],[-366,-66.72],[-351,-66.93],[-341,-67.19],[-332,-67.85],[-315.38,-67.64],[-230.84,-67.73],[-171.06,-66.95],[-138.49,-67.46],[-125,-67.76],[-116,-67.18],[-104,-67.62],[-96,-68.41],[-35.62,-69.75],[-12,-66.33],[-3,-65.73],[0,-65.3]],
 [[-365.4,-111.43],[-171.85,-113.15],[-36.37,-114.45]]
]

export function footways(host,x,z,y,r){
 const paths=[],roads=[],{places}=host
 function put(id,kind,points,width=.48){
  if(!points.some(([a,b],i)=>i&&overlaps(x,z,r,a,b,points[i-1][0],points[i-1][1])))return
  paths.push({id,kind,points,width})
 }
 function frame(place,X,N,yaw,key){
  const a=yaw*radians,c=cos(a),s=sin(a)
  return (name,line,offsets,height)=>offsets.forEach(t=>{
   put(place+'-'+name+'-'+t,key,line.map(([u,v])=>[X+c*u-s*(v+t),-N-s*u-c*(v+t),height]),.58)
  })
 }
 if(host.lantern||places.groups.get('wuhou')?.visible){
  const X=arcade?-106.96:-1573.96,N=arcade?32.76:-1409.24
  const way=frame('wuhou',X,N,-Math.atan(.047)/radians,'shrine')
  way('plaza',[[-26,-8.4],[-14,-10.2],[-6,-11.8],[10,-10],[24,-7.4],[31,-4.8],[42,.1],[50,1.77]],[-.78,.72])
  way('first',[[-1.15,5.6],[-1.15,52.4]],[0])
  way('garden',[[.63,5.7],[.63,53.2]],[0])
  way('tablets',[[-18,35.5],[17.45,35.5]],[0])
  way('courtyard',[[-.93,68.2],[-.93,102.56]],[0])
  way('hall',[[.73,68.2],[.73,102.56]],[0])
  way('colonnade',[[-16.41,100.3],[16.61,100.3]],[0])
  const lane=frame('wuhou',X,N,-Math.atan(.047)/radians,'jinli')
  const walk=[[62.06,5.24],[58.488,11.465],[54.69,17.21],[54.127,27.69],[53.94,58.58],[53.44,101.24]]
  for(const d of [-.86,.91])lane('lantern'+d,walk.map(([u,v])=>[u+d,v+d*(v<18?.58:0)]),[0])
 }
 if(host.lantern)return {paths,roads}
 // Smooth pedestrian strips follow either side of the independent set.
 if(host.district&&host.wayfinding.edges)for(const e of host.wayfinding.edges){
  for(const offset of [-7.48,7.48,10.44]){
   const points=[]
   for(let s=13;s<e.d-10;s+=3.5){
    const [u,v]=e.at(s,offset)
    points.push([u,v,host.ht(u,-v)-.055])
   }
   put('stroll-'+e.name+offset,'curb',points,.28)
  }
 }
 if(!arcade&&places.groups.get('kuanzhai')?.visible){
  const way=frame('kuanzhai',-1000.23848,652.37948,-27.4,'alley')
  alleys.forEach((poly,i)=>way(i,poly,i===0?[-1.14,1.22]:[-.82,.87]))
 }
 if(!arcade&&places.groups.get('ifsmall')?.visible&&y<6){
  // ifs_mall.apron, bounded by windows on the east side, planters at -34.2.
  const way=frame('ifsmall',1427,-271.5,180+Math.atan2(150.3,96.1)/radians,'plaza')
  way('front',[[-168,0],[91,0]],[-32.21,-27.24,-23.66,-17.82,-13.59])
  for(const u of [-105.2,-38.2,5.21,39.98,69.5])way('across'+u,[[u,-32.1],[u,-12.1]],[0])
 }
 if(places.groups.get('east')?.visible){
  const way=frame('east',gateX,-gateZ,-22.22,'station')
  for(const k of [-1,1]){
   // east_square.forecourt_height. Distinct concourse levels are resolved
   // against the live slabs, including the sloped transition to the city.
   const extent=k<0?450:321
   way(k+'axis',[[extent*k,0],[204*k,0]],[-13.51,-8.66,-4.14,-1.56,2.81,5.42,11.26,16.33])
   for(const u of [241,288,338,388])if(u<extent)way(k+'cross'+u,[[u*k,-76],[u*k,76]],[0])
  }
 }
 // Access lanes in transport.py are pairs of consecutive strips with
 // distance along the road in uv.x and crossfall in uv.y. Use only
 // non-degenerate triangles so the masking used by Places remains effective.
 for(const group of host.streets.loaded.values()){
  if(!group.visible)continue
  const mesh=group.children[0],g=mesh?.geometry
  if(!mesh?.visible||!g?.attributes.lane)continue
  const {x:X,y:Y,z:Z}=mesh.position
  const u=x-X,v=z-Z,h=y-Y
  // Several adjacent 4096 m tiles may already be resident. Preparing a
  // complete distant road tile would cost more than surveying this visit.
  const bounds=g.boundingBox
  if(bounds&&(bounds.min.x>u+r||bounds.max.x<u-r||bounds.min.z>v+r||bounds.max.z<v-r))continue
  if(!bounds&&(abs(u)>2112+r||abs(v)>2112+r))continue
  const P=g.attributes.position.array,L=g.attributes.lane.array,U=g.attributes.uv.array,I=g.index.array,B=prepare(g)
  let prev=null
  const sides=new Map()
  for(let q=0,k=0;q<B.length;q+=6,k+=3*pickChunk){
   if(B[q]>u+r||B[q+2]>v+r||B[q+3]<u-r||B[q+5]<v-r||B[q+1]>h+5||B[q+4]<h-5)continue
   const end=min(I.length,k+3*pickChunk)
   for(let i=k;i<end;i+=3){
    const a=I[i],b=I[i+1],c=I[i+2]
    if(a===b||a===c||b===c)continue
    const type=L[a*4],flags=L[a*4+1],half=L[a*4+2]*.125
    if(type>2&&type!==14){
     const ax=X+P[3*a],az=Z+P[3*a+2],bx=X+P[3*b],bz=Z+P[3*b+2],cx=X+P[3*c],cz=Z+P[3*c+2]
     if(min(ax,bx,cx)<=x+r&&max(ax,bx,cx)>=x-r&&min(az,bz,cz)<=z+r&&max(az,bz,cz)>=z-r)
      roads.push({ax,az,bx,bz,cx,cz,ay:Y+P[3*a+1],by:Y+P[3*b+1],cy:Y+P[3*c+1],
       av:U[2*a+1],bv:U[2*b+1],cv:U[2*c+1],half:flags&128?half:Infinity})
    }
    // First triangle of the first cross-strip. Require continuity even
    // for a split at the tile edge. Skip tracks narrower than the default
    // pedestrian reservation and all elevated, cycle, rail and stair strips.
    if(b!==a+1||c<=b||c-a>7||U[2*a]>=U[2*c]||flags&32||U[2*a+1]>=-.01)continue
    const span=c-a
    if(abs(U[2*a+1]+U[2*(c-1)+1])>.005||abs(U[2*a]-U[2*(c-1)])>.001)continue
    // Rank 2 also includes rural tracks. Reserve it for a named pedestrian
    // area, rather than assuming that width alone implies pedestrian access.
    const path=type===1&&half>=.73||type===2&&half>=2.42&&
     /步行|栈道|人行|游步|绿道|锦里|巷子/.test(host.foot.wayfinding.near(X+P[3*a],-Z-P[3*a+2])?.name||'')
    const curb=type>=4&&type<=7&&flags&128&&-U[2*a+1]-half>1.03
    const yulin=!arcade&&type===5&&places.groups.get('yulin')?.visible&&abs(X+P[a*3]+347)<408&&
     abs(Z+P[a*3+2]-3076.32+.02681*(X+P[a*3]))<12
    if(!path&&!curb&&!yulin)continue
    if(abs(P[a*3+1]-h)>5||!overlaps(u,v,r+half+3,P[a*3],P[a*3+2],P[c*3],P[c*3+2]))continue
    if(prev!==a)sides.clear()
    prev=c
    const at=(j,t)=>{
     const opposite=j+span-1
     const f=.5+.5*t/U[2*opposite+1]
     return [X+P[3*j]+f*(P[3*opposite]-P[3*j]),Z+P[3*j+2]+f*(P[3*opposite+2]-P[3*j+2]),
             Y+P[3*j+1]+f*(P[3*opposite+1]-P[3*j+1])]
    }
    function join(t,kind,width){
     if(!sides.has(t)){
      const pts=[at(a,t)]
      paths.push({id:mesh.id+'-'+a+'-'+Math.round(t*100),kind,points:pts,width})
      sides.set(t,pts)
     }
     sides.get(t).push(at(c,t))
    }
    if(path)join(0,'path',min(.62,half-.56))
    if(curb&&min(L[4*a+3],L[4*c+3])>78){
     const side=(half-U[2*a+1])*.5
     for(const sign of [-1,1])join(sign*side,'curb',0)
    }else if(!path)sides.clear()
    // The made-to-measure pavements in yl_lanes.py span 5.56–13.3 m.
    if(yulin)for(const side of [-8.48,8.38])join(side,'yulin',.56)
   }
  }
 }
 return {paths,roads}
}

// Covered ground-level intersections, centre lines, railway beds and cycle
// lanes win over a walkable strip, even when it was authored separately.
export function trafficSurface(roads,x,z,y){
 for(let k=0;k<roads.length;k++){
  const p=roads[k]
  if(x<min(p.ax,p.bx,p.cx)||x>max(p.ax,p.bx,p.cx)||z<min(p.az,p.bz,p.cz)||z>max(p.az,p.bz,p.cz))continue
  const a=p.bx-p.ax,b=p.bz-p.az,c=p.cx-p.ax,d=p.cz-p.az
  const det=a*d-b*c
  if(abs(det)<1e-6)continue
  const u=((x-p.ax)*d-(z-p.az)*c)/det,v=(a*(z-p.az)-b*(x-p.ax))/det
  if(u<-.00001||v<-.00001||u+v>1.00001)continue
  if(abs(y-((1-u-v)*p.ay+u*p.by+v*p.cy))>1.82)continue
  if(abs((1-u-v)*p.av+u*p.bv+v*p.cv)<p.half+.41)return true
 }
 return false
}
