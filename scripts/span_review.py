"""Diagnostic overlay of candidates in retained bridge cases. No modifications."""
from stock import *
from surface_data import array
from functools import lru_cache
from sino_register import LABELS,regrid
@lru_cache(maxsize=6)
def info(k):
 return {r[1]:r for r in stock(k,elevated=False)[0]}
@lru_cache(maxsize=8)
def channels(k):
 i,j=map(int,k.split('_'));return array(k,'lc'),LABELS[regrid(i,j)]
def run():
 R=read('checks/v2/bridge_overlap_first.json')['features']
 keep=[t for t in R if t[2]=='retained']
 ref={j for r in keep for j in r[6]}
 traces={oid:(g,t)for key in ['rail','road']for g,t,oid in data(key)if oid in ref}
 reviewed={}
 for id,k,m,A,B,delZ,roads,x,n,c,name in sorted(keep,key=lambda t:t[1]):
  g,oid,title,h,mn,src,level,use,point,attr=info(k)[id]
  W,L=sorted(np.linalg.norm(np.diff(s.get_coordinates(g.oriented_envelope),axis=0)[:2],axis=1))
  l=traces[roads[0]][1]
  area=round(A/L,1)
  f=[]
  x0,y0,x1,y1=g.bounds
  dx=max(1.25,math.sqrt(A/4900.))
  e,u=np.mgrid[x0:x1:dx,y0:y1:dx]
  valid=s.contains_xy(g,e.ravel(),u.ravel())
  e=e.ravel()[valid];u=u.ravel()[valid]
  left,bottom,right,top=rect(*map(int,k.split('_')))
  for a in channels(k):
   if a is None or len(a)<2:f.append([0]*6);continue
   idx=np.floor((e-left)*len(a)/T).astype(int);rows=np.floor((top-u)*len(a)/T).astype(int)
   valid=(0<=idx)&(idx<len(a))&(0<=rows)&(rows<len(a))
   Y=a[rows[valid],idx[valid]]
   f.append([round(100*float(np.mean(Y==q))) if len(Y)else 0 for q in (6,7,1,2,8,0)])
  reviewed[id]=dict(k=k,kind=c,name=name,height=h,area=A,width=round(W),length=round(L),avgWidth=area,rate=round(100*B/A),classPct=f,way=label(l)or l.get('highway')or l.get('railway'),roadType=l.get('railway',l.get('highway')),refs=roads)
 dump('checks/v2/span-review.json',reviewed)
if __name__=='__main__':run()
