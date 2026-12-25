"""Estimate the roof palette from the 2021 spectral composite. Only used in the viewer."""
from base import *
from terrain import L,U,raster
from concurrent.futures import ThreadPoolExecutor
def tile(item):
 k,count,*_=item
 if count==0:return
 r=read('city/buildings/'+k+'.json')
 x,y=np.array([a[10:12] for a in r]).T
 col=((x-L)/8).astype(int); row=((U-y)/8).astype(int)
 a=np.stack([c[row,col] for c in bands],axis=1).astype('f4')
 area=np.array([t[8] for t in r]);h=np.array([t[3] for t in r])
 ndvi=(a[:,3]-a[:,0])/(a[:,3]+a[:,0]+.01)
 # A roof centre is only useful at this resolution on larger structures.
 value=np.clip((a[:,:3]-[7.,9.,13.])/[119.,115.,105.],0,1)**.66
 avg=value.mean(1,keepdims=True)
 color=np.clip((.215+avg*.835)+(value-avg)*1.25,.23,.92)
 confidence=np.clip((area-90)/300.,0,1)*np.clip((.48-ndvi)/.18,0,1)
 confidence[(a[:,:3].min(1)<8)|(h>95)]=0
 confidence[np.array([bool(t[12]) or t[5]=='doc' for t in r])]=0
 np.rint(np.column_stack([color,confidence])*255).astype('u1').tofile('city/roof/'+k+'.bin')
 return [k,int(np.count_nonzero(confidence>.02))]
if __name__=='__main__':
 Path('city/roof').mkdir(exist_ok=True)
 bands=[raster('s2_'+str(b)) for b in range(1,5)]
 with ThreadPoolExecutor(4) as pool:items=[t for t in pool.map(tile,read('checks/buildings.json')) if t]
 dump('checks/roof.json',items);print('estimated roof tone',sum(t[1] for t in items))

