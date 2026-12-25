"""Perspective study of the Yulin East Road block.
Reference photo by the local news service, republished at
https://news.ifeng.com/c/8hzNXzAaZao . Only hand-matched corners and lines.
WGS84 OSM inside Chengdu metre frame. Image is approx 1080 x 658 pixels.
"""
from scipy.optimize import least_squares
import numpy as np
from math import atan2,degrees
from pathlib import Path
import json
def proj(v,xyz):
 x,n,h,az,tilt,focal=v[:6]
 U,V,H=np.asarray(xyz).T
 a,b=np.deg2rad([az,tilt])
 dx=U-x
 dn=V-n
 dh=H-h
 T=dx*np.cos(a)+dn*np.sin(a)
 A=-dn*np.cos(a)+dx*np.sin(a)
 B=dh*np.cos(b)-T*np.sin(b)
 Z=dh*np.sin(b)+T*np.cos(b)
 return np.stack([540+focal*A/Z,329-focal*B/Z],-1)
# H relative to the western block's base of -3.59.
def obs(v):
 # Independent allowance for varying cornice elevations.
 R,W,R4867=v[6:9]
 return [
  ((-526.92,-3080.57,21.8),(233,236),3),
  ((-526.92,-3080.57,21.03),(233,262),5),
  ((-526.92,-3080.57,18.2),(233,345),8),
  ((-526.92,-3080.57,15.15),(233,426),9),
  ((-478.5,-3079,21.8),(418,305),18),
  ((-468.3,-3076.8,21.56),(423,302),17),
  ((-430.3,-3077.1,21.56),(463,324),17),
  ((-468.79,-3099.86,R),(666,346),7),
  ((-468.4,-3113.61,R),(750,346),8),
  ((-468.79,-3099.86,.2),(665,526),14),
  ((-417.9,-3098.38,R),(596,367),12),
  ((-478.7,-3119.9,W),(865,334),21),
  ((-324.0,-3095.8,R4867),(588,355),27),
  ((10000,-2823,0),(536,366),20)
 ]
def fit():
 v0=np.array([-558.1,-3091.4,17.44,1.53,1.9,878.,20.54,18.78,20.53])
 scale=np.array([12,3,2.94,2.6,3.52,274.,2.33,2.03,2.18])
 def err(v,raw=False):
  p,q,s=zip(*obs(v))
  delta=proj(v,p)-np.asarray(q)
  if raw:return delta
  return np.r_[(v-v0)/scale,(delta/np.array(s)[:,None]).ravel()]
 res=least_squares(err,v0,loss='soft_l1')
 v=res.x
 print(np.round(v,3), 'fov',round(2*degrees(atan2(329,v[5])),3))
 print(np.round(err(v,True),2))
 print('range',np.round(np.percentile(np.linalg.norm(err(v,True),axis=1),[25,50,90]),2))
 return v
if __name__=='__main__':fit()
