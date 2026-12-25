"""Model the four-level Queqiao, Sandaoyan Town, Pidu."""
from quearch import *
def build():
 p=Qiao();m=GLB()
 p.cap();mainspan(p);approaches(p)
 if '--stone' not in sys.argv:
  from quehall import hall
  hall(p)
  from quegarden import bank
  bank(p)
 print(len(p.f),'faces')
 top=round(max(v[2]for v in p.v),3)
 p.export(m,'三道堰 · 鹊桥',oid=BUILDING,source='photo',key=TID,span=top,area=1310.58,use='bridge',floors=4,basis='地图轮廓 · 公开层数与照片比例',
  links=REFERENCES,replaces=[BUILDING],mirror=p.mirror,roadspace=[round(x,6)for x in (*p.xy,72.,10.93,p.co,p.si)],
  detailText='桥上轮廓约 75 × 17 米。郫都区融媒体资料明确为四层三孔桥。桥台、水位、屋脊高度、檐口、引道及照明按现场图估算。',**p.gdn.export())
 publish(m,'queqiao')
 if '--commit' in sys.argv:
  assert '--stone' not in sys.argv
  # Keep a clear lower floor even in the overview mesh, with pier pairs outside the roadbed.
  posts=[[round(x,4),round(y,4),.196]for i in np.linspace(-35.12,35.12,14)for k in (-7.536,7.536)for x,y in [p.geo(i,k)]]
  revise({BUILDING:dict(key=TID,title='三道堰 · 鹊桥',source='photo',height=top,minimum=round(DECK+3.93,3),levels=4,kind='bridge',tags={'_posts':posts},reason='原估高匹配到了附近的遥感值。桥楼采用郫都区融媒体中心记录的四层和地图轮廓，檐高与支点按多角度照片推算。')})
if __name__=='__main__':build()
