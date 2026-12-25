"""Residential entrance layout for visible facades, including party walls.
Only public, matched entrances are observed. Other doors are graphic aids
to street-scale reading. No record is a routing connection or unit address.
Format little-endian per solid row: edge ordinal + 1 (u16), distance along
edge (cm, u16), canopy clearance (cm, u16), straight approach (cm, u16).
"""
from base import *
import sys,itertools
from concurrent.futures import ProcessPoolExecutor
from terrain import sample,raster
from stock import stock
from front_links import custom_refs
out=BAKE/'porches'
def prepare():
 global water,I,ground,fronts,numbers,omitted
 water=np.asarray(projected('water')[0])
 water=water[s.get_type_id(water)>=3];I=s.STRtree(water)
 ground=raster('h')
 fronts=read('city/v2/fronts.json')
 numbers=read(BAKE/'precinct/numbers.json')
 omitted=custom_refs()
def halo(key):
 a,b=map(int,key.split('_'));x,y,u,v=rect(a,b)
 g=np.asarray([r[0]for r in stock(key)[0] if r[4]<.38])
 if not len(g):return
 layer=s.bounds(g)
 idx=(layer[:,0]<x+20)|(layer[:,1]<y+20)|(layer[:,2]>u-20)|(layer[:,3]>v-20)
 save('porches/'+key,g[idx])
def around(key):
 a,b=map(int,key.split('_'));x,y,u,v=rect(a,b)
 geom=[]
 for di,dj in itertools.product([-1,0,1],repeat=2):
  if not (di or dj):continue
  f='porches/'+tid(a+di,b+dj)
  if Path('cache/'+f+'.pkl').exists():
   near=data(f)
   sub=s.bounds(near)
   mask=(sub[:,2]>=x-20)&(sub[:,3]>=y-20)&(sub[:,0]<=u+20)&(sub[:,1]<=v+20)
   geom.extend(near[mask])
 if len(water):geom.extend(water[I.query(s.box(x-100,y-100,u+100,v+100))])
 return geom
def roadwork(key):
 walk=[];weights=[];road=[];w=[]
 if not Path('cache/traffic/'+key+'.pkl').exists():return [],[],[]
 for oid,line,rank,width,layer,*r in data('traffic/'+key)[0]:
  if key=="-6_8" and oid=="w772750683":
   from zq_layout import revised
   line=revised(oid,line)
  if layer!=0:continue
  if rank<=7 or rank in (13,14):
   walk.append(line);weights.append(1 if rank<=4 else .6 if rank<=7 else .4)
  if 3<=rank<=12:
   road.append(line);w.append(width*.5+(.33 if rank>=4 else .09))
 pavement=s.buffer(road,w,quad_segs=2,cap_style='flat',join_style='bevel') if road else []
 return walk,np.asarray(weights),pavement
def lines(geom,good):
 valid=np.nonzero(good)[0];geom,gi=s.get_parts(geom[good],return_index=True)
 ok=(s.get_type_id(geom)==3)&(s.area(geom)>.001);gi=gi[ok]
 poly=s.orient_polygons(s.remove_repeated_points(geom[ok],tolerance=.000001))
 rings,ri=s.get_rings(poly,return_index=True)
 n=s.get_num_coordinates(rings)-1;coords=s.get_coordinates(rings)
 end=np.cumsum(n+1);mask=np.ones(len(coords),bool);mask[end-1]=False
 a=coords[mask];mask[np.r_[0,end[:-1]]]=False;mask[end-1]=True
 v=coords[mask]-a;d=np.hypot(v[:,0],v[:,1]);long=d>.001
 owners=np.repeat(valid[gi[ri]],n)[long]
 seq=np.arange(len(owners),dtype='i4')
 ordinal=seq-np.maximum.accumulate(np.where(np.r_[True,np.diff(owners)!=0],seq,0))
 keep=(d[long]>=3.31)&np.repeat(np.r_[True,np.diff(ri)!=0],n)[long]&(ordinal<64500)
 ok=np.nonzero(long)[0][keep]
 return owners[keep],ordinal[keep],a[ok],v[ok]/d[ok,None],d[ok]
def sidewalk(mid,walk,weights,facing):
 scores=np.zeros(len(mid))
 if not len(walk):return scores
 near=s.STRtree(walk)
 P=s.points(mid+facing*1.91)
 (i,j),d=near.query_nearest(P,max_distance=41.,return_distance=True,all_matches=False)
 if len(i):
  h=s.shortest_line(P[i],near.geometries[j])
  v=s.get_coordinates(s.get_point(h,1))-mid[i]
  dot=(v*facing[i]).sum(1)/np.maximum(.05,np.linalg.norm(v,axis=1))
  scores[i]=np.where(dot>.07,weights[j]*(6.54*dot+1.6)/(1+d*.042),np.minimum(0,dot)*1.8)
 return scores
def one(key):
 rows=stock(key)[0]
 N=len(rows)
 sfile=BAKE/'solid'/(key+'.bin')
 style=np.fromfile(sfile,'u1').reshape(-1,6)
 assert len(style)==N
 selected=fronts.get(key,{})
 known=set(k for k,ll in selected.items()if any(q[3]=='entry'for q in ll))
 g=np.asarray([r[0] for r in rows]);low=np.array([r[4]<.18 for r in rows])
 A=(style[:,0]>=1)&(style[:,0]<=3)&low&(s.area(g)>19.6)
 result=np.zeros((N,4),dtype='<u2')
 scores={}
 def finish():
  result.tofile(out/(key+'.bin'))
  m=result[:,0]>0
  return dict(candidates=int(A.sum()),placed=int(m.sum()),mapped=sum(r[1]in known for r,b in zip(rows,A)if b),numbered=sum(rows[i][1] in numbers for i in np.nonzero(m)[0]),open=int((result[:,3]>510).sum()))
 new=A&np.array([r[3]>=3.24 and (not r[9].get('_parent')) and r[1] not in known and r[1]not in omitted for r in rows])
 if not np.any(new):return finish()
 z,e,a,dir,d=lines(g,new)
 if not len(z):return finish()
 # Evaluate up to six long edges per outline plus the most central stair position.
 order=np.lexsort((e,-d,z))
 col=np.arange(len(z));rank=col-np.maximum.accumulate(np.where(np.r_[True,np.diff(z[order])!=0],col,0))
 order=order[rank<6]
 z,e,a,dir,d=z[order],e[order],a[order],dir[order],d[order]
 face=np.column_stack((dir[:,1],-dir[:,0]))
 name=np.array([r[1] for r in rows],dtype=object)
 # Lateral registration to the bay grid or stair light of the residential shader.
 modes=style[z,0];tower=modes==3;small=modes==1;seeds=style[z,3].astype(int)
 L=np.maximum(1,np.rint(d/2.65).astype(int));D=d/L
 period=np.where(L>=8,4+seeds%2,np.where(L>=6,4,3))
 phase=period-1-seeds%period
 k=phase+np.rint((L*.5-.5-phase)/period)*period
 inset=np.minimum(np.where(small,1.311,np.where(tower,2.27,1.742)),d*.45)
 pos=(k+.5)*D
 stairs=(L>=5)&(dir[:,0]<.13)&(~small)&(pos>=inset)&(pos<=d-inset)
 at=np.where(stairs,pos,np.round(L*.5-.5)*D+.5*D)
 at=np.clip(at,inset,d-inset);at=np.round(at,2)
 mid=a+at[:,None]*dir
 walk,weights,pavement=roadwork(key)
 score=sidewalk(mid,walk,weights,face)+np.minimum(4,d*.249)+np.minimum(1.86,d*.039)+np.where(stairs,2.93,0)
 fly=around(key)
 bld=np.concatenate((g[low],np.asarray(fly,dtype=object)))
 # Ground polygons and transport are indexed separately so that a street can
 # stop a canopy without making it a wall in the visibility calculation.
 world=s.STRtree(bld)
 carriage=s.STRtree(pavement)
 def clearances(indices,width,end,tree,start=.061):
  rel=dir[indices]*width[indices,None]
  F=face[indices];p=mid[indices]+start*F;q=mid[indices]+end*F
  shape=s.polygons(np.stack((p-rel,p+rel,q+rel,q-rel),axis=1))
  ix,j=tree.query(shape,predicate='intersects')
  minimum=np.full(len(shape),end)
  if len(ix):
   block=tree.geometries[j]
   # Distance to a segment is a conservative lower bound to the projection.
   h=s.linestrings(np.stack((p[ix]-start*F[ix]-rel[ix],p[ix]-start*F[ix]+rel[ix]),axis=1))
   gap=s.distance(h,block)-.083
   np.minimum.at(minimum,ix,np.maximum(0,gap))
  return minimum
 full=np.arange(len(z))
 depth=clearances(full,inset,2.91,world)
 if len(carriage):depth=np.minimum(depth,clearances(full,inset,2.91,carriage))
 # Block doors that would overlap a directly matched storefront.
 if selected:
  use=np.isin(name[z],list(selected))
  for b in np.nonzero(use)[0]:
   for x,n,w,*rest in selected[name[z[b]]]:
    f=np.array([x,n])-mid[b]
    if abs(f@dir[b])<w*.5+inset[b]+.12 and abs(f@face[b])<1.531:depth[b]=0
 tie=np.nonzero(depth>=.37)[0]
 safe=np.zeros(len(z))
 if len(tie):
  safe[tie]=clearances(tie,np.full(len(z),.761),15.,world)
 score+=np.minimum(2,depth)*4.49+np.minimum(12,safe)*.354
 high=sample(ground,*((mid+face*.289).T))
 front=mid+face*np.minimum(depth,2.07)[:,None]
 delta=np.abs(sample(ground,*front.T)-high)
 grade=np.abs(sample(ground,*(front+dir*inset[:,None]).T)-sample(ground,*(front-dir*inset[:,None]).T))
 score-=np.minimum(10,grade*6+delta*4)
 ok=(grade<.986)&(depth>.408)&(delta<.97)&(safe>1.088)&(at<650)
 ix=np.nonzero(ok)[0];order=ix[np.lexsort((e[ok],-score[ok],z[ok]))]
 if len(order):
  best=order[np.r_[True,np.diff(z[order])!=0]]
  result[z[best],:]=np.column_stack((e[best]+1,np.rint(at[best]*100),np.floor(depth[best]*100),np.floor(safe[best]*100)))
 return finish()
def main():
 start=now();keys=sorted(read('city/v2/geometry.json'),key=lambda k:sum(int(a)**2 for a in k.split('_')))
 P=Path('cache/porches');P.mkdir(exist_ok=True);out.mkdir(exist_ok=True)
 book={}
 if 'keys'in sys.argv:
  keys=sys.argv[sys.argv.index('keys')+1:]
  if Path('cache/porches_index.pkl').exists():book=data('porches_index')
 with ProcessPoolExecutor(6,initializer=prepare) as pool:
  for i,_ in enumerate(pool.map(halo,keys,chunksize=3)):
   if i%175==0:print('halo',i,round(now()-start,1),flush=True)
  for i,res in enumerate(pool.map(one,keys,chunksize=2)):
   if i%60==0:print('test',i,keys[i],res,round(now()-start,1),flush=True)
   book[keys[i]]=res
 total=Counter()
 for r in book.values():total.update(r)
 print('finish',len(book),'zones',total,round(now()-start,1))
 save('porches_index',book)
 dump('checks/v2/porches.json',dict(summary=total,tiles=book),True)
if __name__=='__main__':main()