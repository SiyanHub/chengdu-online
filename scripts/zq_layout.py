"""Local interpretation of the rebuilt square. The source road is preserved
in the raw vectors, only shortened where it cuts across the plaza."""
from math import sin,cos,pi
KEY='-6_8'
ORIGIN=(-25911.78,31191.67)
T=pi/15
C=cos(T);S=sin(T)
def geo(x,y):
 return ORIGIN[0]+x*C-y*S,ORIGIN[1]+x*S+y*C
def local(x,n):
 a=x-ORIGIN[0];b=n-ORIGIN[1];return a*C+b*S,b*C-a*S
def village(x,n):
 u,v=local(x,n)
 return 59<v<519 and -v*1.019+8<u<1.006*v-7 and .81*v-456<u<540-.99*v
def revised(oid,g):
 if oid!='w772750683':return g
 import shapely as sh
 pts=list(g.coords)
 if local(*pts[-1])[1]>31:raise ValueError('review source road again')
 return sh.LineString(pts[:-1]+[geo(-.35,111.7),geo(3.83,80.32),geo(4.127,68.16)])
