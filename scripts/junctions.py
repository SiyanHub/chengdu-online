"""Metric intersection footprints for the existing OSM road ribbons.
Use only common centreline vertices on the ground plane. Do not infer a
connection from a projected crossing. Opposed carriageways form one
paved crossing, except where an intervening island or separate street
is too wide to combine. Crossings are preserved from the OSM features.
"""
from base import *
from scipy.spatial import cKDTree
import sys
DIR=Path('cache/junctions')
def ref(oid,g):return (oid,round(g.length,3),tuple(g.coords[0]))
def key(pt):return (round(pt[0],3),round(pt[1],3))
def grouping(pairs,points):
 centres=[v[0] for v in points]
 leaders=range(len(centres))
 parents=list(leaders)
 bins=[[i] for i in leaders]
 def root(i):
  while i!=parents[i]:
   parents[i]=parents[parents[i]];i=parents[i]
  return i
 for i,j in pairs:
  u,v=root(i),root(j)
  if u==v:continue
  if len(bins[u])+len(bins[v])>7:continue
  # Avoid percolation down a whole street.
  if any(math.dist(centres[a],centres[b])>39 for a in bins[u] for b in bins[v]):continue
  parents[v]=u;bins[u].extend(bins[v]);bins[v]=[]
 return [g for g in bins if g]
def allways():
 ways=[];tiles={};byref={}
 for k in sorted(read('checks/v2/transport_sources.json')['tiles']):
  lst=[]
  for oid,g,rank,w,z,ends,lanes,drive,clear,spd in data('traffic/'+k)[0]:
   if z or not 4<=rank<=7 or w<2.75 or w>42:continue
   if k=='-6_8' and oid=='w772750683':
    from zq_layout import revised
    g=revised(oid,g)
   name=ref(oid,g)
   if name in byref:q=byref[name]
   else:
    q=len(ways);byref[name]=q
    ways.append((g,w,rank,drive,name))
   lst.append(q)
  tiles[k]=lst
 return ways,tiles
def joints(ways):
 # Only store references at repeated coordinates. A node also records its
 # station along the complete polyline, before clipping at tile edges.
 seen={};dup=defaultdict(list)
 for i,(g,w,r,d,name) in enumerate(ways):
  co=s.get_coordinates(g)
  axis=np.r_[0,np.cumsum(np.linalg.norm(np.diff(co,axis=0),axis=1))]
  for j,(x,y) in enumerate((np.rint(co*1000)).astype('i8').tolist()):
   pt=(x,y)
   if pt in seen:
    if not dup[pt]:dup[pt].append(seen[pt])
    dup[pt].append((i,float(axis[j])))
   else:seen[pt]=(i,float(axis[j]))
 del seen
 points=[]
 for (x,y),linked in dup.items():
  p=x*.001,y*.001
  arms=[];widths=[];ranks=[]
  for i,station in linked:
   g,w,r,d,_=ways[i]
   bound=min(9.,max(3.8,w*.54))
   ori=g.interpolate(station)
   for sign in [-1,1]:
    if (sign<0 and station<.125) or (sign>0 and g.length-station<.125):continue
    q=g.interpolate(max(0.,station+sign*bound))
    if q.distance(ori)<.09:continue
    t=(q.x-ori.x)/q.distance(ori),(q.y-ori.y)/q.distance(ori)
    widths.append(w);ranks.append(r)
    arms.append((t,w,r,d,i,station,sign))
  if len(arms)<3:continue
  a,b=arms[0][0]
  if not any(abs(a*v-b*u)>.317 for (u,v),*_ in arms[1:]):continue
  points.append((p,arms,max(widths),max(ranks)))
 return points
def run():
 start=now()
 ways,tiles=allways()
 print('ground ways',len(ways),round(now()-start,1),flush=True)
 points=joints(ways)
 print('nodes',len(points),round(now()-start,1),flush=True)
 xy=np.asarray([p[0] for p in points])
 pairs=[]
 for i,j in sorted(cKDTree(xy).query_pairs(28.3)):
  a=points[i];b=points[j]
  if min(a[3],b[3])<5:continue
  di=math.dist(a[0],b[0])
  # Divided carriageways generally share a perpendicular through street.
  if di>a[2]*.55+b[2]*.55+10.05:continue
  if di>5.5:
   if not (any(t[3] for t in a[1]) and any(t[3] for t in b[1])):continue
   if set(t[4] for t in a[1]).isdisjoint(t[4] for t in b[1]):continue
  pairs.append((i,j))
 groups=grouping(pairs,points)
 offsets=defaultdict(list);bytile=defaultdict(list);classes=Counter();hulls=0
 for group in groups:
  verts=[];perimeter=[]
  rank=max(points[q][3] for q in group)
  for j in group:
   pt,arms,mx,_=points[j]
   x,y=pt
   for (ux,uy),w,r,d,i,u,sign in arms:
    cross=[width for (a,b),width,*_ in arms if abs(ux*b-uy*a)>.32]
    if not cross:continue
    reach=max(cross)*.5+1.512
    if rank>=5 and r>=5:reach+=.515
    # Marks and vehicles retreat far enough to clear the primary road.
    if max(cross)/w>=.37 or r<6:offsets[i].append((u,reach))
    vx=x+ux*reach;vy=y+uy*reach
    for sigma in [-1,1]:
     verts.append((vx+sigma*uy*w*.5,vy-sigma*ux*w*.5))
    perimeter.append((vx,vy))
  if len(verts)<4:continue
  face=s.MultiPoint(verts).convex_hull
  if face.geom_type!='Polygon' or face.area<7 or face.area>3150:continue
  face=face.simplify(.07)
  # Short bevels round corners without replacing the OSM road alignment.
  if rank>=5:
   rr=min(1.127,.07*math.sqrt(face.area))
   core=face.buffer(-rr,quad_segs=1)
   if not core.is_empty:face=core.buffer(rr,quad_segs=1)
  x,y=face.centroid.coords[0]
  if math.hypot(x+547,y+8303)<39:
   print('Jiaozi joint',len(group),np.round(face.bounds,1),round(face.area),flush=True)
  classes[len(group)]+=1;hulls+=1
  i,j,a,b=tile_of(np.asarray(face.bounds))
  for ix in range(i,a+1):
   for ny in range(j,b+1):
    tile=tid(ix,ny)
    cell=face if i==a and j==b else face&s.box(*rect(ix,ny))
    if cell.geom_type=='Polygon' and cell.area>.202:bytile[tile].append((cell,rank))
 DIR.mkdir(exist_ok=True)
 for k,ids in tiles.items():
  result={}
  for i in ids:
   if i in offsets:
    d={}
    for a,b in offsets[i]:d[a]=max(d.get(a,0.),b)
    result[ways[i][-1]]=np.array(sorted(d.items()))
  save('junctions/'+k,(result,bytile[k]))
 stats=dict(ways=len(ways),nodes=len(points),plazas=hulls,groups=classes,tiles=len(bytile),cuts=sum(len(set(i)) for i in offsets.values()))
 dump('checks/v2/junctions.json',stats,True)
 print(stats,round(now()-start,1))
if __name__=='__main__':run()

def conform(patches):
 # Convex patches. Intersect with exactly the same 32 m triangles used by
 # the elevation sampler. A native vectorised clip avoids cambers on slopes.
 from terrain import STEP
 if not patches:return
 faces=np.asarray([f for f,_ in patches])
 l,b,r,t=s.bounds(faces).T
 l=np.floor(l/STEP).astype(int);r=np.floor(r/STEP).astype(int)
 b=np.floor(b/STEP).astype(int);t=np.floor(t/STEP).astype(int)
 w=r-l+1;h=t-b+1
 length=w*h
 start=np.cumsum(length)-length
 idx=np.repeat(np.arange(len(patches)),length)
 n=np.arange(len(idx))-start[idx]
 x=(l[idx]+n%w[idx])*STEP;y=(b[idx]+n//w[idx])*STEP
 anchors=np.c_[x,y]
 tris=np.array([[[0,0],[0,STEP],[STEP,STEP]],[[0,0],[STEP,STEP],[STEP,0]]])
 # Terrain has triangles from upper left to lower right? Sampler condition
 # fx+fy<=1, fy measured southwards: diagonal is SW to NE.
 grids=s.polygons((anchors[:,None,None,:]+tris[None,:,:,:]).reshape(-1,3,2))
 groups=s.intersection(np.repeat(faces[idx],2),grids)
 groups=s.get_parts(groups)
 groups=s.orient_polygons(groups[s.area(groups)>1.e-5])
 n=s.get_num_coordinates(groups)-1
 if len(n)==0:return
 pos=s.get_coordinates(groups)
 keep=np.ones(len(pos),bool);keep[np.cumsum(n+1)-1]=False
 pos=pos[keep]
 offsets=np.repeat(np.cumsum(n)-n,n-2)
 pts=np.arange(len(offsets))-np.repeat(np.cumsum(n-2)-(n-2),n-2)+offsets+1
 return pos,np.c_[offsets,pts,pts+1]
def signed(dist,cuts):
 if cuts is None or not len(cuts):return np.full_like(dist,50.)
 # Two nearest directions determine the usable approach. Include one more
 # junction in case the width of a divided lane exceeds the centre spacing.
 at=np.searchsorted(cuts[:,0],dist)
 limit=np.full_like(dist,50.)
 for step in (-2,-1,0,1):
  c=cuts[(at+step).clip(0,len(cuts)-1)]
  limit=np.minimum(limit,np.abs(dist-c[:,0])-c[:,1])
 return limit
