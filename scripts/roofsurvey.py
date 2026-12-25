"""Roofs with open sides. Cache the same post centres for the city and street levels.
No new footprints are inferred. Associations with point-only booths are restricted
to shells on the corresponding road inside the point's mapped position error.
"""
from stock import *
from placekit import *
from sitework import into,sitegrade,axis
from math import atan2,cos,sin,hypot,pi,ceil
import shapely as sh
def frame(g,roads):
 p=g.oriented_envelope
 a=np.diff(sh.get_coordinates(p),axis=0)[:2];length=np.linalg.norm(a,axis=1)
 q=np.argmax(length)
 # Choose the cross-road axis by the local tangent; a side-on canopy can be deeper than wide.
 u=a/length[:,None]
 along=[];drives=[]
 for v in roads:
  oid,r,rank,w,layer,ends,lanes,d,*_=v
  station=r.project(g.centroid)
  val=min(r.length,station+8.)
  p0=np.array(r.interpolate(max(0.,station-8.)).coords[0])
  v=np.array(r.interpolate(val).coords[0])-p0
  if hypot(*v)<.05:continue
  tangent=v/hypot(*v)
  if not layer:along.append(abs(u@tangent))
  if not layer and d:drives.append(tangent*d)
 if along:q=np.argmin(np.mean(along,axis=0))
 if u[q,0]<0:u[q]*=-1.
 psi=atan2(*u[q,::-1]);x,n=p.centroid.coords[0]
 X=Place(x,n,psi);L=into(g,X)
 sign=0
 if drives:
  vote=np.array(drives)@np.array([-sin(psi),cos(psi)])
  if np.min(vote)>.44:sign=1
  if np.max(vote)<-.44:sign=-1
 return X,L,float(length[q]),float(length[1-q]),psi,sign
def roadset(k):
 return [row for row in data('traffic/'+k)[0] if 3<=row[2]<=10 and row[4]>=0]
def signs(t,links):
 a=label(t)
 if not a:
  cnt=Counter(label(v[2])for v in links if label(v[2]))
  if cnt:a=cnt.most_common(1)[0][0]
 if not a:return ''
 if '收费' in a:return a
 return a+'收费站'
def gate(g,road,raw,links,oid):
 p,L,W,D,a,sign=frame(g,road)
 if min(W,D)<4.4:return
 # Rate the point match using the perpendicular direction of the local road.
 if not raw:
  if not links or not road or not (10.4<W<162 and 7.47<D<34):return
  if g.area/(W*D)<.686:return
  if min((sh.Point(v[:2]).distance(g)for v in links),default=20)>1.6:return
  if not any(t[2]>=6 and t[1].intersection(g).length>min(D*.44,6.)for t in road):return
  if min(abs(2*p.local(*q[:2])[1]/D) for q in links)>1.131:return
 # Centre the islands on the widest usable strip through the mapped shape.
 deck=L.buffer(-.67,quad_segs=2)
 widest=sh.LineString()
 yy=0
 for e in [0,.116,-.116,.217,-.217]:
  y=D*e
  col=sh.LineString([(-W,y),(W,y)]).intersection(deck)
  for interval in sh.get_parts(col):
   if interval.length>widest.length+.092*W:
    widest=interval;yy=y
 if widest.length<7.3:return
 x0,_,x1,_=widest.bounds
 N=max(1,round(widest.length/5.99))
 if widest.length/N<5.21 and N>1:N-=1
 if widest.length/N>6.97 and N<3:N+=1
 xs=np.linspace(x0,x1,N+1)
 on_deck=oid=='c498022'
 if on_deck:
  # Node n4546940563 is on w37379944, above a service road, not at ground level.
  xs=np.array([-6.031,-.562,4.907]);sign=1
 poles=[]
 for x in xs:
  ys=[]
  for beta in [-1,1]:
   for d in (.174,.12,.07,.04):
    y=yy+beta*D*d
    if L.contains(sh.Point(x,y).buffer(.392,quad_segs=3)):
     ys.append(y);break
  for y in ys or [yy]:
   poles.append([*p.geo(x,y),.315])
 Z=sitegrade(p,sh.get_coordinates(L.segmentize(3.)))
 base=6.03+float(Z.max())+.26
 # Two canopies in Chengren sit at ground level adjacent to elevated approaches.
 over=any(r[4]>0 and r[1].distance(g)<.001 for r in road)
 if over:base=4.452+max(float(Z.max()),0.)
 if on_deck:base=11.285;over=False
 under=round(base,3)
 h=round(under+(.48 if over else 1.626 if W>40 else 1.341),3)
 return dict(anchor=p.xy,angle=a,width=W,depth=D,axis=yy,islands=xs.tolist(),posts=poles,sign=sign,
  gate=True,over=over,deck=on_deck,kind='roof',h=h,min=under,shape=g,area=g.area,match='roof' if raw else 'point',points=[q[3]for q in links])
def shelter(g,roads,t,kind,src,H):
 p,L,W,D,a,_=frame(g,[])
 if min(W,D)<.86:return
 B=L.buffer(-min(D*.19,.71),quad_segs=2,join_style='mitre')
 if B.is_empty or B.area<.64:return
 posts=[]
 for r in sh.get_parts(B):
  if r.area<.64:continue
  pts=sh.get_coordinates(r.simplify(.21).segmentize(11.4))[:-1]
  for x,y in pts:
   if posts and any((x-u)**2+(y-v)**2<.92 for u,v in posts):continue
   X,N=p.geo(x,y)
   if any(t[4]==0 and sh.Point(X,N).distance(t[1])<t[3]*.5+.35 for t in roads):continue
   posts.append((x,y))
 if len(posts)<2:return
 # Explicit height tags always win. Heights inferred from area/usage include a grade allowance.
 z=sitegrade(p,sh.get_coordinates(L.segmentize(3.)))
 high=float(z.max())
 if high-float(z.min())>3.15 or high>3.5:return
 use=t.get('amenity','')
 roof_height=num(t.get('roof:height'),0)
 if src in ('osm','tag'):h=H
 else:
  if use=='fuel':h=6.68
  elif use=='marketplace':h=6.78 if g.area<1750 else 8.1
  elif kind=='carport':h=3.14
  elif g.area<55:h=3.53
  elif g.area>3200:h=9.03
  else:h=5.123 if D>7.5 else 4.175
  h+=max(0,high)
  if src=='floor' and H>h:h=H
 h=round(h,3);under=round(h-max(.22,min(.935,max(W,D)*.018))-roof_height,3)
 if under-high<1.7:return
 rad=.131 if D<5 else .172 if D<14 else .216
 return dict(gate=False,anchor=p.xy,angle=a,h=h,min=under,posts=[[*p.geo(*q),rad]for q in posts],kind=kind,usage=use)
def run():
 nodes=[u for u in data('tollnodes')if u[2].get('barrier')=='toll_booth']
 tolls=[];others={};traffic=defaultdict(list)
 for g,t,oid in data('osm_outlines'):
  if t.get('barrier')=='toll_booth':tolls.append(g);others[oid]=t
  elif t.get('building') in ('roof','carport'):others[oid]=t
  else:continue
  traffic[tid(*tile_of(np.asarray(g.centroid.coords[0])))].append(oid)
 tree=sh.STRtree(tolls)
 extra=defaultdict(list)
 for x,n,t,i in nodes:
  p=sh.Point(x,n);k=tid(*tile_of(np.asarray([x,n])))
  if not tree.query(p,predicate='dwithin',distance=12.).size:
   extra[k].append(p);traffic.setdefault(k,[])
 catalog={};inspect={};counts=Counter()
 traffic['-1_-2'].append('c3432801')
 for k,ids in sorted(traffic.items()):
  rows=inputs(*map(int,k.split('_')))
  if not rows:continue
  nearby=set(ids)
  if extra[k]:
   idx=sh.STRtree([q[0] for q in rows])
   _,ri=idx.query(extra[k],predicate='dwithin',distance=1.6)
   nearby.update(rows[j][1] for j in ri)
  if not nearby:continue
  f=roadset(k);lines=sh.STRtree([r[1]for r in f])
  filtered,_=modifications(k)
  for g,oid,title,h,mn,src,lv,use,anchor,t0 in rows:
   if oid not in nearby:continue
   t=others.get(oid,t0)
   if oid in manual() or mn or t.get('_parent'):continue
   links=[v for v in nodes if sh.Point(*v[:2]).distance(g)<4.6]
   ways=[f[j] for j in sorted(lines.query(g,predicate='dwithin',distance=.2))]
   raw=t.get('barrier')=='toll_booth';roof=use in ('roof','carport')
   obj=None
   if oid=='c3432801':
    # Near n4546940563 at Chengya. A second rectangle has nearly the same
    # bearing, width and height estimate as the gate 14 m to the south.
    # Preserve the raw outline above the two verifiably overlapping roads.
    x,y=g.centroid.coords[0];edge=sh.get_coordinates(g.buffer(-.71,join_style=2))[:-1]
    obj=dict(anchor=(x,y),gate=False,kind='roof',angle=0.,min=11.017,h=12.036,
     posts=[[*z,.265]for z in edge],usage='estimatedRoof',
     note='位于成雅收费点北侧，地面辅路与高架匝道均穿过原轮廓。按相邻站棚尺寸推断为附属顶盖，需实地核对。')
    counts['auxiliary']+=1
   if raw or links and (roof or use in ('cbResidential','cbIndustrial','cbPublic','cbCommercial','yes')) and oid not in filtered:
    obj=gate(g,ways,raw,links,oid)
    if obj:
     obj['title']=signs(t,links)
     obj['roads']=[v[0]for v in ways]
     counts['explicit' if raw else 'point']+=1
    elif raw:print('review booth',oid)
   if not obj and roof and oid not in filtered and oid not in cuts().get(k,{}) and oid not in road_cuts(k):
    obj=shelter(g,ways,t,use,src,h)
    if obj:counts['shelter']+=1;counts[t.get('amenity','other')]+=1
   if not obj:continue
   catalog.setdefault(k,{})[oid]=obj
   counts['post']+=len(obj['posts'])
   inspect[oid]=dict(key=k,**{u:v for u,v in obj.items() if u not in ('shape','posts')},postCount=len(obj['posts']),baseline=[title,h,src,use])
 print(counts,len(catalog),len(inspect))
 if counts['explicit']<61:raise RuntimeError('missing toll footprints')
 dump('checks/v2/roofsurvey.json',dict(counts=counts,records=inspect))
 save('roofsurvey',catalog)
if __name__=='__main__':run()
