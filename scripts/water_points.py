"""Water candidates for local reflection plane fitting. Source OSM river/lake geometry."""
from buildings import *
from roads import load_lines
def run():
 h=raster('h');results={}
 for i,j in tiles(bounds()[0]):
  k=tid(i,j);p=[]
  l,b,r,u=rect(i,j)
  for t in load_lines(i,j):
   kind,g=t[:2]
   if kind=='water' and g.area>900:
    if g.area<6000:
     v=g.representative_point()
     if l<=v.x<r and b<=v.y<u:p.append((v.x,v.y))
     continue
    clip=s.intersection(g,s.box(l,b,r,u))
    for a in parts(clip):
     if a.area<150:continue
     n=max(1,round(a.exterior.length/154))
     pts=s.line_interpolate_point(a.exterior,np.arange(n)/n,normalized=True)
     p.extend(s.get_coordinates(pts))
     x,y=a.representative_point().coords[0];p.append((x,y))
     if a.area>220000:
      ll,bb,rr,uu=a.bounds;xx,yy=np.meshgrid(np.arange(ll+60,rr,190),np.arange(bb+60,uu,190))
      use=s.contains_xy(a,xx,yy)
      p.extend(np.array([xx[use],yy[use]]).T)
   elif kind=='river' and t[3]>=14:
    gg=g.intersection(s.box(l,b,r,u))
    if gg.is_empty:continue
    pts=s.line_interpolate_point(gg,np.arange(0,gg.length,92))
    p.extend(s.get_coordinates(pts))
  if p:
   x,n=np.asarray(p).T
   results[k]=np.round(np.stack((x,-n,sample(h,x,n)),axis=1),2).tolist()
 print(len(results),sum(len(r) for r in results.values()))
 dump('city/v2/water.json',results)
if __name__=='__main__':run()
