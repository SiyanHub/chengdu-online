"""QA for tributary masks. Comparisons measure the rendering grid and are
not an estimate of real body-of-water area. No changes to source data.
"""
from base import *
from PIL import Image
from foundation import find_in,into,Place
from shapely import union_all,box,contains_xy
from shoreline import STATS
def evaluate():
 tileset={r[0] for r in read('checks/v2/surface.json') if r[1]>0}
 reports={k:read(STATS/(k+'.json'))for k in tileset}
 fields=['before_m2','after_m2','removed_m2','mappedLoss_m2','onFootprint_m2','leftOnFootprint_m2']
 summary={k:sum(r[k] for r in reports.values())for k in fields}
 assert summary['before_m2']==summary['after_m2']+summary['removed_m2']
 assert summary['mappedLoss_m2']==summary['leftOnFootprint_m2']==0
 counts=Counter(t['step']for t in reports.values())
 summary.update(gridTiles=len(tileset),gridStep_m=counts,changedTiles=sum(t['removed_m2']>0 for t in reports.values()))
 p=Place(2752.59,543.03,-28*np.pi/180)
 x,y=np.meshgrid(np.arange(-55,156),np.arange(-152,192))
 east,north=p.geo(x,y)
 e=np.int32((east-2048)*.5);u=np.int32((2048-north)*.5)
 old=np.asarray(Image.open('cache/banks_before/1_0.png'))[:,:,0][u,e]
 new=np.asarray(Image.open('city/v2/ground/1_0.png'))[:,:,0][u,e]
 g=union_all([into(u,p)for u in find_in('water',(2540,333,3024,850)).values()])
 hit=contains_xy(g.buffer(1.),x,y)
 before=int(np.count_nonzero((old>128)&~hit));after=int(np.count_nonzero((new>128)&~hit))
 assert before>0 and after<before*.11
 summary.update(notes='整分块格网诊断，含市界以外格点。以地表建模分辨率计算，非实测面积。小于 1024 像素的远区分块保留原判读。矢量水体与水系线优先。',sample339={'size':int(x.size),'tolerance_m':1.0,'before':before,'after':after},topChanges=sorted([(k,t['removed_m2']) for k,t in reports.items()],key=lambda x:-x[1])[:24])
 print(summary)
 dump('checks/v2/water_qa.json',summary,True)
if __name__=='__main__':evaluate()