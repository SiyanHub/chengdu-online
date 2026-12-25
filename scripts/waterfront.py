"""Mapped Jinjiang embankment geometry, promenade profiles and lighting inferred from site photography."""
from placekit import *
from anshun_fine import axis
import pyogrio
import random
import math
ctr=(1926.35,-1732.16)
def banklines():
 a,_,w,p=pyogrio.raw.read('city/Chengdu_vectors.gpkg',layer='water',bbox=(800,-2700,3200,-600))
 body=sh.from_wkb(w)
 body=sh.union_all(body[sh.area(body)>2000]);bridge=sh.Point(ctr)
 river=next(a for a in sh.get_parts(body) if a.covers(bridge))
 river=sh.orient_polygons(sh.simplify(river,1.1,preserve_topology=True))
 edge=river.boundary.intersection(bridge.buffer(555))
 for g in sh.get_parts(edge):
  if g.length<30:continue
  # Right normal should point toward the dry bank.
  t=g.interpolate(g.length/2);w=g.interpolate(g.length/2+1)
  if river.contains(sh.Point(t.x+w.y-t.y,t.y-w.x+t.x)):g=sh.reverse(g)
  yield g
def flatten(xyz,i,j):
 # Regularise only the channel at Anshun. Keep grid edges identical across cells.
 if (i not in (0,1) or j not in (0,-1)):return
 x=xyz[:,0]+i*4096-ctr[0];y=-xyz[:,2]+j*4096-ctr[1]
 s=np.cos(axis);t=np.sin(axis)
 across=s*x+t*y;along=-t*x+s*y
 ramp=np.clip((66-np.abs(across))/33,0,1)*np.clip((139-np.abs(along))/75,0,1)
 xyz[:,1]=xyz[:,1]*(1.-ramp)-12.434*ramp
def quay():
 rng=random.Random(449)
 p=Place(*ctr,axis)
 grey=0x998F7C;stone=0xC9C1B1;wood=0x664A3D;metal=0x43473F
 amber=(1.,.488,.125)
 total=0
 p.section('合江亭至九眼桥 · 沿河步道与护栏',STONE)
 for g in banklines():
  total+=g.length
  step=1.92;N=max(2,round(g.length/step))
  ar=sh.get_coordinates(sh.line_interpolate_point(g,np.linspace(0,g.length,N+1)))
  x,y=p.local(*ar.T)
  raw=sample(ground(),*ar.T)-p.elev
  # Front of retaining wall reaches a little into the wet mask.
  level=1.73+(raw-1.15)*.58+np.maximum(0,raw-2.6)*.34
  level=np.maximum(raw+.24,level)
  ramp=np.clip((67-np.abs(x))/32,0,1)*np.clip((147-np.abs(y))/88,0,1)
  level=level*(1-ramp)+1.96*ramp
  norm=np.gradient(np.column_stack((x,y)),axis=0)
  right=norm[:,::-1]*[1,-1]/np.linalg.norm(norm,axis=1,keepdims=True).clip(.001)
  def v(i,d,h):return x[i]+right[i,0]*d,y[i]+right[i,1]*d,level[i]+h
  for i in range(N):
   near=abs(y[i])<10.15 and abs(x[i])<47
   light=1. if abs(y[i])<238 else .844
   # Stone front, deck and angled bank on the dry side.
   for (d,h,D,H,tone,bri,surf) in [
    (-1.34,-5,-1.34,-.245,grey,.114,STONE),
    (-1.34,-.245,-1.34,-.152,wood,.039,WOOD),
    (-1.365,-.152,-1.365,-.081,gold,.92,METAL),
    (-1.41,-.081,-1.41,0,stone,.27,STONE),
    (-1.41,0,-.78,0,stone,.12,STONE),
    (-.78,.02,1.78,.02,0x9E8D7A,.06,MARBLE),
    (1.78,0,3.84,-.65,0x73805B,.023,FOLIAGE),
    (3.84,-.65,3.84,-4,0x5B5846,.014,STONE)]:
    p.q(v(i,d,h),v(i+1,d,h),v(i+1,D,H),v(i,D,H),scaled(tone,rng.uniform(.95,1.055)),bulb(amber,bri*light),surf)
   if near:continue
   a=-1.08
   p.block(*v(i,a,.43),.165,.165,.895,grey,bulb(amber,.152))
   p.block(*v(i,a,.912),.211,.21,.124,stone,bulb(amber,.339))
   for h,diam in [(.12,.082),(.54,.049),(.76,.086)]:
    p.beam(v(i,a,h),v(i+1,a,h),diam,diam,stone if h>.6 else metal,bulb(amber,.12),STONE)
   for f in [.25,.5,.75]:
    r=np.array(v(i,a,.335))*(1-f)+np.array(v(i+1,a,.335))*f
    p.block(*r,.048,.048,.427,metal,bulb(amber,.042))
   if i%5==1:
    p.block(*v(i,a,1.069),.245,.245,.258,0xF5C782,bulb(amber,4.7),MARBLE)
    p.block(*v(i,a,1.21),.292,.292,.047,metal,bulb(amber,.193),METAL)
   if i%13==7 and abs(y[i])>14:
    a=1.541
    p.pipe(v(i,a,.02),v(i,a,4.36),.083,metal,bulb(amber,.059),METAL,N=6,r2=.067)
    p.block(*v(i,a,3.925),.38,.38,.081,metal,bulb(amber,.332))
    p.block(*v(i,a,4.125),.269,.27,.493,0xE9C98F,bulb(amber,5.),MARBLE)
    p.block(*v(i,a,4.41),.414,.414,.11,metal,bulb(amber,.38))
    p.revolve(*v(i,a,0)[:2],[(level[i]+4.45,.293),(level[i]+4.68,.039)],wood,bulb(amber,.07),WOOD,6)
   if i%15==0 and abs(y[i])>20:
    a=1.55
    for h,s in [(.431,.44),(.872,.094)]:
     p.beam(v(i,a,h),v(i+1,a,h),s,.093,wood,bulb(amber,.061),WOOD)
    for j in (i,i+1):p.block(*v(j,a,.445),.088,.094,.919,metal,bulb(amber,.071))
   if i%2==0 and abs(y[i])>13:
    p.ellipsoid(*v(i,2.539,.08),1.05,1.027,.61,rng.choice([0x45562B,0x4D6231,0x526426]),bulb((.26,.347,.076),.106 if i%6==2 else .036),FOLIAGE,N=7,K=4,smooth=False)
 return p,total
gold=0xD6A862
if __name__=='__main__':
 m=GLB()
 q,measure=quay()
 q.export(m,'锦江沿岸 · 滨河步道',shorelineLength=measure,source='OSM · profile and fixtures are inferred')
 publish(m,'jinjiang')
 print('Total bank length',round(measure,1))
