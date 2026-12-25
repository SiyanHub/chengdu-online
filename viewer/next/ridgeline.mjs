// Complex hipped roofs. Recover the true hip, ridge and valley lines directly
// from the GLB triangles, so the same cap tiles work offline and in the viewer.
export function ridgeLines(indices,pos,start,stop,x,z,top){
 const pairs=new Map,paths=[]
 const pt=i=>[pos[3*i]+x,pos[3*i+1],pos[3*i+2]+z]
 for(let i=start*3;i<stop*3;i+=3){
  const p=[pt(indices[i]),pt(indices[i+1]),pt(indices[i+2])]
  if(Math.min(p[0][1],p[1][1],p[2][1])<top-.002||Math.max(p[0][1],p[1][1],p[2][1])<top+.005)continue
  const [a,b,c]=p
  const u=b.map((v,k)=>v-a[k]),v=c.map((w,k)=>w-a[k]),det=u[0]*v[2]-v[0]*u[2]
  if(Math.abs(det)<.0001)continue
  const gx=(u[1]*v[2]-v[1]*u[2])/det,gz=(u[0]*v[1]-v[0]*u[1])/det
  for(let j=0;j<3;j++){
   const a=p[j],b=p[(j+1)%3],s=a.join('/'),t=b.join('/'),key=s<t?s+':'+t:t+':'+s
   const first=pairs.get(key)
   if(!first){pairs.set(key,[gx,gz]);continue}
   const dx=b[0]-a[0],dz=b[2]-a[2],L=Math.hypot(dx,dz)
   if(L<.062||Math.hypot(gx-first[0],gz-first[1])<.049)continue
   const ridge=(gz-first[1])*dx-(gx-first[0])*dz
   paths.push([(a[0]+b[0])*.5,(a[1]+b[1])*.5,(a[2]+b[2])*.5,dx/L,dz/L,L,b[1]-a[1],ridge>0])
  }
 }
 return paths
}
export function capHips(h,lod,put){
 if(!lod)return
 const temple=h.mode===6,clay=h.form===10||h.form===11
 const edge=temple?.39:clay?.231:.172
 for(const [x,y,z,u,v,w,g,high] of h.ridges||[]){
  if(w<.62&&lod<2)continue
  const limit=high?edge:edge*.52, color=high?(clay?0x6b4838:0x484944):0x383532
  put(x,y+limit*.214,z,u,v,w+.061,limit*.615,limit,color,23,g)
  if(lod>2&&high)put(x,y+limit*.54,z,u,v,w+.074,limit*.389,limit*.576,clay?0x8d5946:0x675e54,23,g)
 }
}
