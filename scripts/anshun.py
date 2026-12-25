"""Interpretation of Anshun Bridge. Site axis from OSM w842690147. Section heights are estimated."""
import numpy as np,math
from glb import GLB,linear
from terrain import sample,raster
def build(art):
 v=[];cs=[];faces=[]
 center=(1926.35,-1732.16)
 ex,ny=.2975,math.sqrt(1-.2975**2)
 ground=float(sample(raster('h'),*center))
 def quad(a,b,c,d,color):
  n=len(v)
  v.extend([a,b,c,d]);cs.extend([color]*4)
  faces.extend([(n,n+1,n+2),(n,n+2,n+3)])
 def beam(x,y,z,w,b,h,col):
  t=np.array([[x+i*w*.5,y+j*b*.5,z+k*h*.5] for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
  for a in range(4):quad(t[a],t[(a+1)%4],t[(a+1)%4+4],t[a+4],col)
  quad(t[4],t[5],t[6],t[7],col);quad(t[0],t[3],t[2],t[1],col)
 stone=(185,176,157);edge=(227,216,186);tile=(66,75,77);crest=(102,112,111)
 column=(137,49,30);wood=(108,54,34);wall=(209,192,155);glass=(61,89,91);gold=(209,157,84)
 # Arched intrados, masonry surrounds, pier caps and parapets.
 for x,r,rise in [(-27,9.23,3.85),(0,14.78,4.9),(27,9.23,3.85)]:
  angles=np.linspace(math.pi,0,41)
  for a,b in zip(angles,angles[1:]):
   x1=x+r*math.cos(a);x2=x+r*math.cos(b)
   z1=rise*math.sin(a)-.6;z2=rise*math.sin(b)-.6
   quad([x1,9.6,z1],[x2,9.6,z2],[x2,-9.6,z2],[x1,-9.6,z1],stone)
   for sign in [-1,1]:
    y=9.6*sign
    quad([x1,y,z1],[x2,y,z2],[x2,y,5.3],[x1,y,5.3],stone)
    y=9.7*sign
    quad([x1,y,z1],[x2,y,z2],[x2,y,z2+.43],[x1,y,z1+.43],edge)
 for sign in (-1,1):
  beam(16.275*sign,0,1.5,3,19.2,7.6,stone)
  beam(38.365*sign,0,1.5,4.27,19.2,7.6,stone)
  for side in (-1,1):
   beam(16.275*sign,9.68*side,2.1,3.4,1.4,5.7,stone)
   beam(16.275*sign,9.68*side,4.99,3.85,1.8,.34,edge)
 beam(0,0,5.53,81,21.1,.58,stone)
 beam(0,0,5.89,81,21.6,.22,edge)
 for y in [-10.4,10.4]:
  beam(0,y,6.78,81,.25,.15,edge)
  for x in np.linspace(-40.35,40.35,61):beam(x,y,6.45,.24,.24,.97,stone)
 # Two storeys with recessed timber bays and stone walkways.
 def chamber(x,z,w,d,h):
  beam(x,0,z+h*.5,w,d,h,glass)
  for side in (-1,1):
   y=(d/2+.09)*side
   for xx in np.linspace(x-w/2,x+w/2,round(w/1.45)+1):
    beam(xx,y,z+h*.5,.15,.21,h,wood)
   for f in (.18,.7,.86):beam(x,y,z+h*f,w,.18,.11,gold if f==.86 else wood)
   for xx in np.linspace(x-w/2,x+w/2,round(w/3.6)+1):
    beam(xx,(d/2+1.2)*side,z+h*.5,.32,.32,h,column)
    beam(xx,(d/2+1.2)*side,z+h-.22,.95,.62,.27,column)
   beam(x,(d/2+1.2)*side,z+h-.36,w+.7,.32,.29,column)
   beam(x,side*(d/2+1.55),z+.49,w+.5,.24,.76,wall)
  beam(x,0,z+h,w+.4,d+3.45,.34,wood)
 def roof(x,z,w,d,rise):
  # Curved, flaring tile planes over a hipped ridge.
  def p(a,t,sg):
   width=w*.5-(1-t)*d*.32
   return [x+a*width,sg*t*d*.5,z+(1-t)**1.75*rise+(abs(a)**7)*(.25+.9*t**3)]
  for sign in (-1,1):
   for j in range(8):
    lo=j/8;hi=(j+1)/8
    for k in range(24):
     a=k/12-1;b=(k+1)/12-1
     quad(p(a,lo,sign),p(b,lo,sign),p(b,hi,sign),p(a,hi,sign),tile if j<7 else crest)
     if j==7:
      c=p(a,1,sign);e=p(b,1,sign)
      quad(c,e,[e[0],e[1],e[2]-.3],[c[0],c[1],c[2]-.3],column)
    for k in range(12):
     def side(a,t):
      q=p(sign,t,1);q[1]*=a;q[2]-=.75*(1-abs(a)**3)*t**3;return q
     a=k/6-1;b=(k+1)/6-1
     quad(side(a,lo),side(a,hi),side(b,hi),side(b,lo),tile if j<7 else crest)
  beam(x,0,z+rise+.11,w-d*.64+.5,.42,.46,crest)
 chamber(0,6.01,72,10,3.8);roof(0,9.8,78,16,2.3)
 for x,wid,upper in [(-28,12,3.1),(-15.5,11.5,2.1),(0,18,3.8),(15.5,11.5,2.1),(28,12,3.1)]:
  chamber(x,10.8,wid,8,upper)
  roof(x,10.8+upper,wid+2.6,13.6,2.6 if x==0 else 1.9)
 for x in (-35.9,35.9):
  for y in (-3.5,3.5):beam(x,y,8.3,.38,.38,4.6,column)
  roof(x,10.18,6.1,11.2,1.7)
 pts=np.asarray(v)
 xx,yy,zz=pts.T
 pts=np.column_stack([ex*xx-ny*yy,zz,-ny*xx-ex*yy])
 colors=np.column_stack([(linear(cs)*255+.5).astype('u1'),np.full(len(cs),255,dtype='u1')])
 mat=art.material('Anshun stone, tile and timber',twoside=True)
 art.mesh('Anshun_Bridge',pts,faces,mat,colors=colors,translate=[center[0],ground,-center[1]],extras=dict(osm='w842690147',axis_m=81,model='Estimated section and pavilion form',height_m=round(float(pts[:,1].max()),2)))
 return len(faces)
if __name__=='__main__':
 art=GLB();print(build(art));art.write('city/Anshun.glb')

