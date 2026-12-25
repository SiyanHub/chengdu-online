from buildings import *
from glb import GLB,linear
from concurrent.futures import ProcessPoolExecutor
import mapbox_earcut as e
def init():
 global h,dist,centers
 h=raster('h')
 limit,dist=bounds()
 for g in dist.values():s.prepare(g)
 centers={k:g.bounds for k,g in dist.items()}
def palette(hgt,kind,oid,t):
 # Neutral, diagrammatic material families. They do not represent measured facade colours.
 walls=(218,215,205);roof=(190,190,182)
 if hgt>35:walls,roof=(208,213,211),(197,202,201)
 if hgt>95 or kind in ('office','hotel','commercial') or t.get('building:material')=='glass':
  walls,roof=(150,182,192),(185,197,196)
 if kind in ('warehouse','industrial','hangar','cbIndustrial'):roof=(141,163,168)
 if kind in ('temple','shrine','pagoda'):walls,roof=(179,115,78),(92,100,102)
 if hgt<9 and kind not in ('industrial','warehouse'):roof=(161,157,146)
 if oid in ('w475895964','w475895965'):walls,roof=(118,162,181),(214,221,219)
 if oid in DOC and oid.startswith('w653'):walls,roof=(132,164,181),(203,212,210)
 if oid in ('r9109042','r19265450','r19265451'):walls,roof=(127,166,184),(179,207,214) if '19265' in oid else (224,229,221)
 if t.get('_parent')=='w1346091164':
  walls=roof=(234,228,210)
  if t.get('building:colour')=='red' or (hgt>245 and int(hgt//13)%2):walls=roof=(197,69,48)
  elif 204<hgt<230: walls=(109,150,165)
 return walls,roof
def extrude(i,j,rows,designs=None):
 # Array-based indexed mesh. Every footprint retains contiguous triangles for picking.
 orig=[r[0] for r in rows]
 geom,gi=s.get_parts(orig,return_index=True)
 ok=(s.get_type_id(geom)==3)&(s.area(geom)>.001)
 geom=s.orient_polygons(s.remove_repeated_points(geom[ok],tolerance=.000001));gi=gi[ok]
 if len(geom)==0:return
 # Add ring samples for the long wave roof and glass vaults. Triangulate their top separately.
 special=[]
 for k,a in enumerate(gi):
  if rows[a][1] in ('r9109042','r19265450','r19265451'):
   geom[k]=s.segmentize(geom[k],6.)
   special.append(k)
 rings,ri=s.get_rings(geom,return_index=True)
 nr=s.get_num_coordinates(rings)-1
 coords=s.get_coordinates(rings)
 keep=np.ones(len(coords),bool);keep[(nr+1).cumsum()-1]=False
 q=coords[keep]
 if designs is not None:
  # Triangulate in exactly the same precision as the final tile-local positions.
  offset=np.array([T*i,T*j],dtype='f8')
  q=(q-offset).astype('f4').astype('f8')+offset
 n=len(q)
 v=np.arange(n,dtype=np.int32)
 end=nr.cumsum();nxt=v+1;nxt[end-1]=end-nr
 pidx=np.repeat(ri,nr);oidx=gi[pidx]
 r_end=np.cumsum(1+s.get_num_interior_rings(geom))
 polys_end=end[r_end-1]
 top=np.asarray([r[3] for r in rows]);bottom=np.asarray([r[4] for r in rows])
 loc=np.asarray([r[8] for r in rows])
 z=sample(h,loc[:,0],loc[:,1])
 if designs is not None and special:
  from curves import P,surface
  # Same design datum as Global() in globe.py, shared by the three pieces.
  z[gi[special]]=float(sample(h,*P))-2.457
 roof=z[oidx]+top[oidx]
 base=z[oidx]+bottom[oidx]
 ground=sample(h,q[:,0],q[:,1])
 skirt=np.where(bottom[oidx]>.01,base,np.minimum(base-.10,ground-.18))
 styles=np.asarray([palette(r[3],r[7],r[1],r[9]) for r in rows]) if designs is None else designs['color']
 styles=(linear(styles)*255+.5).astype('u1')
 cols=np.full((n,6,4),255,dtype='u1')
 cols[:,0,:3]=styles[oidx,1];cols[:,1:,:3]=styles[oidx,0,None,:]
 # Explicitly tagged single-pitch roofs. Direction is downhill measured clockwise from north.
 # The Global Center perimeter undulates, the central glass vault follows the mapped part.
 sloped=[];first=0
 for k,gix in enumerate(gi):
  stop=polys_end[k];r=rows[gix];attr=r[9]
  if attr.get('roof:shape')=='skillion' and 'roof:height' in attr:
   d=math.radians(num(attr.get('roof:direction')))
   a=q[first:stop]@np.array([math.sin(d),math.cos(d)])
   roof[first:stop]-=(a-a.min())/max(.0001,np.ptp(a))*min(num(attr['roof:height']),top[gix]-bottom[gix]-.001)
   sloped.append(k)
  first=stop
 # In V2 the apex, not the eave, stays at the specified building height.
 pitch_info=None
 drop=np.zeros(len(rows))
 if designs is not None:
  from roofgen import place_ridges,plan_complex,reconcile_storeys
  requested=designs['pitch'].copy()
  pitch_info=place_ridges(rows,geom,gi,q,polys_end,roof,drop,designs)
  plans=plan_complex(i,j,rows,geom,gi,q,polys_end,roof,drop,designs,requested)
  reconcile_storeys(rows,designs,plans,drop,roof,oidx,z)
 # Base positions in tile-local metres. N increases toward negative Z.
 p=np.empty((n,6,3),'f4');norm=np.zeros_like(p);uv=np.zeros((n,6,2),'f4')
 p[:,0]=np.stack([q[:,0]-T*i,roof,T*j-q[:,1]],1)
 p[:,1]=p[:,0];p[:,1,1]=skirt
 p[:,2]=p[:,1];p[:,3]=p[nxt,1];p[:,4]=p[nxt,0];p[:,5]=p[:,0]
 norm[:,0,1]=1;norm[:,1,1]=-1
 edge=q[nxt]-q; length=np.maximum(np.linalg.norm(edge,axis=1),.000001)
 norm[:,2:,0]=(edge[:,1]/length)[:,None];norm[:,2:,2]=(edge[:,0]/length)[:,None]
 # UVs encode wall bays and storey units; zero for roofs. Neutral geometry in external editors.
 levels=np.asarray([r[6] or max(1,round(r[3]/(3.75 if r[3]>100 else 3.15))) for r in rows])
 if designs is not None:levels=designs['levels']
 floorH=np.maximum((top-drop)/np.maximum(levels,1),2.4)[oidx]
 uv[:,3:5,0]=np.maximum(1,np.round(length/2.65))[:,None]
 uv[:,2:,1]=(p[:,2:,1]-z[oidx,None])/floorH[:,None]
 no_windows=np.asarray([r[9].get('_parent')=='w1346091164' or r[3]<3.5 or r[7] in ('roof','shed','temple') for r in rows])
 uv[no_windows[oidx]]=0
 # Build topology. Indexing six vertices per boundary sample separates wall normals and roof normals.
 caps=[];cnt=[];st=0;rs=0
 for k,(stop,re) in enumerate(zip(polys_end,r_end)):
  c=e.triangulate_float64(q[st:stop],np.asarray(end[rs:re]-st,dtype='uint32')).reshape(-1,3)
  caps.append((c+st)*6);cnt.append(len(c));st=stop;rs=re
 cap=np.vstack(caps)
 wall=(6*v[:,None]+[2,3,4,2,4,5]).reshape(-1,3)
 cpoly=np.repeat(np.arange(len(geom)),cnt)
 tris=np.vstack([cap,cap[:,::-1]+1,wall]).astype('u4')
 rec=gi[np.r_[cpoly,cpoly,np.repeat(pidx,2)]]
 ps=p.reshape(-1,3);ns=norm.reshape(-1,3);cs=cols.reshape(-1,4);us=uv.reshape(-1,2)
 # Use cross sections instead of a flat lid for the three curved-roof objects.
 if designs is not None and special:
  roofs=[]
  for k in special:
   idx=gi[k];a0=polys_end[k-1] if k else 0;a1=polys_end[k]
   pos,tri,nn=surface(rows[idx][1],q[a0:a1],nxt[a0:a1]-a0,offset,top[idx],z[idx])
   heights=pos[:a1-a0,1]
   p[a0:a1,0,1]=heights;p[a0:a1,5,1]=heights;p[a0:a1,4,1]=heights[nxt[a0:a1]-a0]
   uv[a0:a1,4:6,1]=(p[a0:a1,4:6,1]-z[idx])/floorH[a0:a1,None]
   roofs.append((idx,a0,pos,tri,nn))
  repl=~(np.isin(rec,gi[special]) & (tris[:,0]%6==0))
  tris=tris[repl];rec=rec[repl]
  for idx,a0,pos,tri,nn in roofs:
   tris=np.vstack([tris,tri+len(ps)]);rec=np.r_[rec,np.full(len(tri),idx)]
   ps=np.vstack([ps,pos]);ns=np.vstack([ns,nn])
   cs=np.vstack([cs,np.broadcast_to(cols[a0,0],(len(pos),4))]);us=np.vstack([us,np.zeros((len(pos),2),'f4')])
 for k in special if designs is None else []:
  idx=gi[k];g=geom[k];ref=rows[idx][1]
  a0=polys_end[k-1] if k else 0; a1=polys_end[k]
  def profile(x,y):
   if ref=='r9109042':
    t=np.clip((y+10085)/572,0,1)
    return 66+34*(.5+.5*np.cos(t*4*np.pi))
   if ref=='r19265450':return 5+50*np.sqrt(np.maximum(0,1-np.minimum(1,np.abs((x+293)/96))**2))
   return 1+12*np.sqrt(np.maximum(0,1-np.minimum(1,np.abs((y+9803)/37))**2))
  height=profile(q[a0:a1,0],q[a0:a1,1])+z[idx]
  p[a0:a1,0,1]=height;p[a0:a1,5,1]=height;p[a0:a1,4,1]=p[nxt[a0:a1],0,1]
  repl=~((rec==idx)&(tris[:,0]%6==0))
  tris=tris[repl];rec=rec[repl]
  l,b,r,u=g.bounds
  if ref=='r19265450':
   cuts=np.arange(l,r+4.01,4)
   boxes=s.box(cuts[:-1],b-1,cuts[1:],u+1)
  else:
   cuts=np.arange(b,u+4.01,4)
   boxes=s.box(l-1,cuts[:-1],r+1,cuts[1:])
  for part in s.intersection(g,boxes):
   for face in parts(part):
    if face.area<.01:continue
    f=s.orient_polygons(face)
    pts=s.get_coordinates(f.exterior)[:-1]
    idz=e.triangulate_float64(pts,np.array([len(pts)],'u4')).reshape(-1,3)
    if len(idz)==0:continue
    pos=np.stack([pts[:,0]-T*i,profile(*pts.T)+z[idx],T*j-pts[:,1]],1)
    nn=np.cross(pos[idz[0,1]]-pos[idz[0,0]],pos[idz[0,2]]-pos[idz[0,0]])
    nn=nn/np.linalg.norm(nn) if np.linalg.norm(nn)>1.e-9 else [0,1,0]
    tris=np.vstack([tris,idz+len(ps)]);rec=np.r_[rec,np.full(len(idz),idx)]
    ps=np.vstack([ps,pos.astype('f4')]);ns=np.vstack([ns,np.broadcast_to(nn,(len(pts),3))])
    cs=np.vstack([cs,np.broadcast_to(cols[a0,0],(len(pts),4))]);us=np.vstack([us,np.zeros((len(pts),2),'f4')])
 for k in sloped:
  sel=caps[k];n0=ps[sel[0]] if len(sel) else None
  if n0 is None:continue
  normal=np.cross(n0[1]-n0[0],n0[2]-n0[0])
  if np.linalg.norm(normal)>1.e-6:ns[np.unique(sel)]=normal/np.linalg.norm(normal)
 if pitch_info is not None:
  from roofgen import add_roofs
  ps,ns,cs,us,tris,rec=add_roofs(ps,ns,cs,us,tris,rec,i,j,cols,pitch_info,drop)
 if designs is not None:
  if plans:
   from roofgen import add_complex
   ps,ns,cs,us,tris,rec=add_complex(ps,ns,cs,us,tris,rec,cols,plans)
  from openposts import add_posts
  ps,ns,cs,us,tris,rec=add_posts(ps,ns,cs,us,tris,rec,i,j,rows,z+bottom,h)
 order=np.argsort(rec,kind='stable');tris=tris[order]
 counts=np.bincount(rec,minlength=len(rows))
 faceend=np.cumsum(counts)
 areas=s.area(orig)
 meta=[];sources=Counter();centroids=s.get_coordinates(s.centroid(orig))
 for k,(g,oid,title,hgt,mn,src,lvl,kind,anchor,t) in enumerate(rows):
  if counts[k]==0:continue
  x,y=centroids[k]
  meta.append([int(faceend[k]),oid,title,hgt,mn,src,lvl,kind,round(float(areas[k]),2),round(float(z[k]+H),2),round(float(x),2),round(float(y),2),t.get('_parent',''),t.get('cbmf','')])
  sources[src]+=1
 return ps,tris,np.asarray(ns,'f4'),cs,us,meta,sources,centroids
def one(pair):
 i,j=pair;key=tid(i,j)
 rows=inputs(i,j)
 if not rows:return [key,0,0,{},{},0]
 result=extrude(i,j,rows)
 if not result:return [key,0,0,{},{},len(rows)]
 v,idx,n,colors,uv,meta,sources,cen=result
 writer=GLB({'tile':key,'units':'m','index':key+'.json'})
 mat=writer.material('Buildings | architectural volume',rough=.74)
 writer.mesh('Buildings_'+key,v,idx,mat,normals=n,colors=colors,uv=uv,translate=[i*T,0,-j*T])
 count=writer.write('city/buildings/'+key+'.glb')
 dump('city/buildings/'+key+'.json',meta)
 counts={}
 for k,g in dist.items():
  l,b,r,u=centers[k]
  if i*T+T/2<l or i*T-T/2>r or j*T+T/2<b or j*T-T/2>u:continue
  a=int(s.contains_xy(g,*cen.T).sum())
  if a:counts[k]=a
 return [key,len(meta),count,sources,counts,len(rows)-len(meta)]
def main():
 qs=tiles(bounds()[0]);out=[]
 if 'trial' in sys.argv:qs=[(0,0),(1,0),(0,-2),(-11,6),(0,-1)]
 with ProcessPoolExecutor(5,initializer=init) as pool:
  for k,res in enumerate(pool.map(one,qs,chunksize=2)):
   if k%70==0 or len(qs)<10:print(k,res,flush=True)
   out.append(res)
 if 'trial' not in sys.argv:dump('checks/buildings.json',out)
 print('total',sum(t[1] for t in out),sum(t[2] for t in out),'skips',sum(t[5] for t in out))
if __name__=='__main__':main()

