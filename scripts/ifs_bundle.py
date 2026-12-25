"""Joint orientation from hand marked features on three published aerial
photographs. This is an interpretation, not geodetic control. All coordinates
are local metres. Heights relative to the garden deck.
"""
from ifs_reference import matrix,project,back,PIX,SEED
from scipy.optimize import least_squares
from math import pi
import numpy as np
def projection(f,i):
 m=matrix(f[i*7:i*7+7])
 if i>0:
  shift=np.array([[-40,-55],[-28,-19]])[i-1]
  m[:2]+=shift[:,None]*m[2]
 return m
def roofcorners(params):
 boxes=params[21:41].reshape(4,5)
 # Each pair of projected edges shares a real world vanishing point.
 # Solve a corner rotation on the far end of the street separately.
 a=np.radians([0,0,0,params[41]])
 p=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])[None]*boxes[:,None,[1,3]]*.5
 X=boxes[:,0,None]+p[...,0]*np.cos(a[:,None])-p[...,1]*np.sin(a[:,None])
 Y=boxes[:,2,None]+p[...,1]*np.cos(a[:,None])+p[...,0]*np.sin(a[:,None])
 H=boxes[:,4,None]+X*0
 return np.stack([X,Y,H],-1)
def observations():
 pub=np.array([[[121,208],[163,237],[243,203],[199,172]],[[200,270],[274,318],[354,274],[275,225]],[[357,370],[457,440],[523,382],[422,322]],[[563,521],[720,563],[741,474],[601,436]]],float)
 night=np.array([[[115,247],[197,266],[248,222],[172,206]],[[228,280],[341,304],[410,243],[302,226]],[[478,317],[635,340],[664,277],[525,258]],[[815,381],[1041,380],[951,299],[792,305]]],float)
 # Shared points on the garden plane. Unseen points have zero weight.
 # 0 panda position, 1 oval centre, 2 central grass, 3 large atrium left back,
 # 4 atrium right back, 5/6 canopy near panda, 7 elevator, 8/9 tower 2 rear-front,
 #10 far left garden projection, 11 canopy junction,12 central planter north elbow.
 marks=np.array([
 [[882,370],[716,273],[499,381],[505,484],[611,359],[570,449],[694,373],[627,292],[606,229],[964,331],[345,629],[286,326],[467,331]],
 [[504,514],[685,418],[539,273],[327,244],[496,305],[520,391],[608,435],[652,365],[821,467],[0,0],[274,186],[572,186],[553,312]],
 [[728,413],[817,287],[576,228],[392,223],[582,247],[647,342],[759,350],[755,252],[0,0],[0,0],[247,205],[687,168],[629,242]]],float)
 return np.stack([PIX,pub,night]),marks
def fit3():
 images,matches=observations()
 # Priors from the mapped footprint, podium edge and preliminary photographs.
 data=np.array([[0,-5,1.381],[17,25,.42],[-32,42,.4],[-76,21,6.45],[-31,21,6.45],[-13,4,5.57],[5,4,5.57],[5,41,0],[47,58,0],[49,-5,0],[-119,36,0],[-22,74,0],[-39,33,.17]])
 P0=SEED.copy();P0[:,2]+=P0[:,3]/2
 S=np.r_[[24.5,24,-4,1680,859,369,7.2],[129,32,-1,1130,502,557,6],[100,28,1,1050,733,420,7.58],P0.ravel(),21.,data[:,:2].ravel()]
 prior=np.array([[1.8,1.4],[12,12],[17,15],[18,7],[17,7],[12,8],[12,8],[17,15],[8,6],[5,7],[14,14],[20,17],[18,11]])
 def residual(t):
  boxes=t[21:41].reshape(4,5);v=roofcorners(t)
  pts=t[42:].reshape(-1,2)
  r=[((boxes-P0)/[3.56,3.424,2.178,2.267,2.19]).ravel(),(np.diff(boxes[:3,4])/1.593),np.diff(boxes[:3,2])/1.236,((pts-data[:,:2])/prior).ravel(),[(t[41]-26)/17]]
  for i in range(3):
   M=projection(t,i)
   err=project(M,v)-images[i]
   r.append((err/(4.731 if i==0 else 3.834 if i==1 else 4.85)).ravel())
   est=project(M,np.c_[pts,data[:,2]])
   good=matches[i,:,0]>0
   delta=(est-matches[i]) /np.array([9,4,10,5,5,14,14,6,24,16,15,14,16])[:,None]
   r.extend([delta[good].ravel(),[(t[7*i+3]-[1700,1000,1150][i])/[774,541,571][i],t[7*i+2]/4.5]])
  return np.concatenate(r)
 f=least_squares(residual,S,method='lm',x_scale='jac',ftol=2e-8)
 return f.x
def details(t):
 out=[]
 for i,(img,marks) in enumerate(zip(*observations())):
  m=projection(t,i)
  res=project(m,roofcorners(t))-img
  out.append(dict(camera=t[i*7:i*7+7].round(4).tolist(),median=round(float(np.median(np.linalg.norm(res,axis=2))),2),worst=round(float(np.max(np.linalg.norm(res,axis=2))),2)))
 return out
if __name__=='__main__':
 t=fit3()
 print(details(t))
 print(t[21:41].reshape(-1,5).round(2),round(t[41],1))
 print(t[42:].reshape(-1,2).round(1))
 for i in range(3):print('errors',i,(project(projection(t,i),roofcorners(t))-observations()[0][i]).round(1).tolist())
 np.save('cache/ifs_photo.npy',t)
