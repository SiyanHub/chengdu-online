"""Attach simple physical supports to the open-side shells even at city scale.
Use one feature index for roof and supports and independent normals on the sides.
"""
import numpy as np
from base import T
from terrain import sample

def add_posts(ps,ns,cs,us,tris,rec,i,j,rows,base,h):
 posts=[];keys=[]
 for k,row in enumerate(rows):
  if not row[-1].get('_posts'):continue
  posts+=row[-1]['_posts']
  keys+=[k]*len(row[-1]['_posts'])
 if not posts:return ps,ns,cs,us,tris,rec
 ids=np.array(keys)
 x,y,r=np.asarray(posts).T
 z0=sample(h,x,y)-.153
 z1=base[ids]+.061
 assert np.all(z1>z0)
 a=np.linspace(0,2*np.pi,9)
 cos=np.cos(a);sin=np.sin(a)
 q=np.empty((len(x),8,4,3),'f4')
 for corner,(u,bottom) in enumerate([(0,True),(1,True),(1,False),(0,False)]):
  q[:,:,corner,0]=x[:,None]-i*T+cos[u:u+8]*r[:,None]
  q[:,:,corner,1]=(z0 if bottom else z1)[:,None]
  q[:,:,corner,2]=j*T-y[:,None]-sin[u:u+8]*r[:,None]
 n=np.zeros_like(q)
 n[:,:,:,0]=(.541196100146197*(cos[1:]+cos[:-1]))[None,:,None]
 n[:,:,:,2]=(-.541196100146197*(sin[1:]+sin[:-1]))[None,:,None]
 ids2=(4*np.arange(len(posts)*8)[:,None]+np.array([[0,1,2,0,2,3]])+len(ps)).reshape(-1,3).astype('u4')
 tris=np.vstack([tris,ids2])
 rec=np.r_[rec,ids.repeat(16)]
 cs=np.vstack([cs,np.broadcast_to(np.array([106,111,112,255],'u1'),(32*len(posts),4))])
 us=np.vstack([us,np.zeros((32*len(posts),2),'f4')])
 return np.vstack([ps,q.reshape(-1,3)]),np.vstack([ns,n.reshape(-1,3)]),cs,us,tris,rec
