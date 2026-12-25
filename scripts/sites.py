"""Separate construction milestones. None of these objects are completed buildings."""
from terrain import *
from glb import GLB,linear
import mapbox_earcut as ear
def draw(art,oid,g,name,period,plan,high,floors,deck,steel):
 x,n=g.centroid.coords[0];h=sample(raster('h'),x,n)
 ring=s.get_coordinates(s.orient_polygons(s.simplify(g,.85)))[:-1]-[x,n]
 slab=(175,170,155);concrete=(156,157,146);columns=(113,122,118);screen=(66,130,131);trim=(239,171,65)
 pts=[];face=[];cols=[]
 def poly(q,bot,top,c):
  k=len(pts);m=len(q)
  for z in [bot,top]:
   pts.extend([[a,z,-b] for a,b in q]);cols.extend([c]*m)
  for i in range(m):
   a=k+i;b=k+(i+1)%m
   face.extend([[a,b,b+m],[a,b+m,a+m]])
  ix=ear.triangulate_float64(q,np.array([m],'u4')).reshape(-1,3)+k
  face.extend(ix[:,::-1]);face.extend(ix+m)
 def column(p,width,z0,z1,mat):
  poly(p+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*width/2,z0,z1,mat)
 isgreen=plan==468
 def profile(height):
  t=height/plan
  return ring*(1-.17*t-.115*t**3 if isgreen else 1-.05*t)
 core=(np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@np.array([[10,7],[-7,10]]) if isgreen else ring*.42)
 poly(core,-1,high,concrete)
 for j in range(floors+1):
  z=j*deck/floors
  p=profile(z);q=profile((j+1)*deck/floors)
  poly(p,z-.46,z,slab if j%15 else columns)
  if j==floors:break
  for a,b in zip(p,np.roll(p,-1,axis=0)):
   for v in np.arange(0,1,1/(2 if isgreen else 8)):
    column(a*(1-v)+b*v,1.12 if v==0 else .59,z-.05,z+deck/floors,columns)
  if j>=floors-3:
   poly(p*1.025,z+.09,z+deck/floors-.2,screen)
   poly(p*1.028,z,z+.21,trim)
  if j and j%16==0:poly(p*1.007,z,z+1,columns)
 if steel>deck:
  for a,b in zip(profile(deck),np.roll(profile(deck),-1,axis=0)):
   for v in np.arange(0,1,.25):column(a*(1-v)+b*v,.94,deck,steel,columns)
 if high-deck>8:
  poly(core*1.11,high-6,high-.6,screen);poly(core*1.12,high-.6,high,trim)
 p=np.asarray(pts);ix=np.asarray(face)
 p=p[ix.ravel()]
 v=p.reshape(-1,3,3);a=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 a/=np.maximum(np.linalg.norm(a,axis=1)[:,None],1.e-8)
 colors=np.column_stack([(linear(np.asarray(cols)[ix.ravel()])*255+.5).astype('u1'),np.full(len(p),255,dtype='u1')])
 extras=dict(phase=period,sourceId=oid,planned_m=plan,modelTop_m=high,footprint_m2=round(g.area,2),floor= floors,deck_m=deck,scope='Schematic construction stage only, not complete or as-built',key=tid(*tile_of(np.array([x,n]))))
 art.mesh(name,p,np.arange(len(p)),0,normals=np.repeat(a,3,axis=0),colors=colors,translate=[x,h,-n],extras=extras)
 return dict(name=name,east=x,north=n,base_m=round(float(h)+H,2),triangles=len(ix),**extras)
if __name__=='__main__':
 config={'w654605329':('绿地蜀峰 · 在建','2026-11',468,400,90,400,400),'w1441617090':('中海天府中心 · 在建','2026-09',489,365,67,320,330)}
 writer=GLB(dict(crs=CRS,vertical_origin_m=H,description='Construction studies only. Dates and uncertainties in SOURCES.md.'))
 writer.material('In progress',twoside=True)
 details=[draw(writer,k,g,*config[k]) for g,t,k in data('construction') if k in config]
 assert len(details)==2
 dump('checks/sites.json',details,True);print(details)
 writer.write('city/Construction.glb')
