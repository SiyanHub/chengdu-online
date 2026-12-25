"""Perspective registration of an oblique rooftop view. See research/ifs.md.
Approximate pixel tie points manually interpreted from Wade & Leta's aerial.
No reference images used as textures or stored locally.
"""
import numpy as np
from scipy.optimize import least_squares
import cv2
from math import pi
# Front-left, front-right, rear-right, rear-left. Decimetres are for the solver.
PIX=np.array([[[510,713],[595,644],[464,590],[377,654]],[[661,577],[743,486],[618,454],[530,534]],[[796,414],[867,341],[752,309],[686,383]],[[934,275],[947,212],[837,202],[820,264]]],float)
SEED=np.array([[-110.64,15.335,-9.114,15.33,7.9],[-71.36,25.27,-9.114,15.33,7.9],[-24.962,28.652,-9.114,15.33,7.9],[21.867,21.69,-10.237,15.33,8.62]])
# Oblique view. Inline polar angle = view ray measured from local X towards local Y.
def matrix(v):
 yaw,pitch,phi=np.radians(v[:3])
 fw=np.array([np.cos(yaw),np.sin(yaw),0])
 east=np.array([np.sin(yaw),-np.cos(yaw),0])
 ray=fw*np.cos(pitch)-np.array([0,0,np.sin(pitch)])
 down=np.cross(ray,east)
 B=np.array([east*np.cos(phi)+down*np.sin(phi),down*np.cos(phi)-east*np.sin(phi),ray])
 f=v[3]
 K=np.array([[f,0,540],[0,f,360],[0,0,1.]])
 offset=np.linalg.solve(K,np.array([v[4],v[5],1]))*f/v[6]
 return K@np.c_[B,offset]
def project(M,p):
 v=np.asarray(p)@M[:,:3].T+M[:,3]
 return v[...,:2]/v[...,2:3]
def back(M,q,h=0):
 H=M[:,[0,1,3]].copy()
 H[:,2]+=h*M[:,2]
 v=np.asarray(q)@np.linalg.inv(H).T[:2]+np.linalg.inv(H).T[2]
 return v[...,:2]/v[...,2:3]
def front(box):
 data=[]
 for x,w,y,d,h in box:
  data.append([[x-w/2,y,h],[x+w/2,y,h],[x+w/2,y+d,h],[x-w/2,y+d,h]])
 return np.array(data)
def fit():
 start=np.r_[[39,26,1,1550,851,359,5.91],SEED.ravel()]
 # Anchor the mapped main tower corners independently of the visible boxes.
 ctl=np.array([[49.5,-5.2,0,967,329,7.8],[47.1,58.4,0,610,225,15],[0,-5,1.35,892,382,14.6],[-130.3,66.3,0,28,505,144.],[-127.9,1.3,0,307,776,44.]])
 def gap(t):
  M=matrix(t)
  box=t[7:].reshape(-1,5)
  return np.r_[((project(M,front(box))-PIX)/4.3).ravel(),((box-SEED)/[1.99,2.76,1.98,2.21,1.26]).ravel(),((project(M,ctl[:,:3])-ctl[:,3:5])/ctl[:,5:]).ravel(),(t[2]-.5)/3.8,(t[3]-1900)/800,(np.diff(box[:,4])/.99),(np.diff(box[:3,2])/1.22)]
 fit=least_squares(gap,start,ftol=1e-8,x_scale='jac')
 M=matrix(fit.x)
 return M,fit.x
if __name__=='__main__':
 M,v=fit()
 print('camera',np.round(v[:7],3))
 boxes=v[7:].reshape(-1,5)
 print('boxes',np.round(boxes,2))
 print('residual',np.round(project(M,front(boxes))-PIX,1))
 print('reference points',np.round(project(M,[[0,-5,1.38],[49,-5,0],[47,58,0],[-130,66,0],[-128,0,0],[-48,118,0],[11,120,0]]),1))
 print('from plan',np.round(back(M,[[652,396],[718,277],[464,413],[281,340],[382,407],[506,516],[360,218],[598,204]]),1))
