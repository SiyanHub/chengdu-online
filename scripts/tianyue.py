"""Directly reviewed compounds, measured footprints + estimated massing. No resident data."""
from base import *
from conservation import revise
from buildings import inputs
import shapely as sh

def register(key,corrections,notes):
 for r in corrections.values():r['key']=key
 revise(corrections)
 path=Path('research/estates.json')
 log=read(path) if path.is_file() else {}
 log.update(notes)
 dump(path,log,True)
 dump('city/v2/references.json',{**read('research/tower-book.json'),**log})

def tianyue():
 key='0_-3'
 orig={b[1]:b for b in inputs(0,-3)}
 notes={};changes={}
 media=['https://i.ifeng.com/c/8KnqjOkJ5D5','https://www.sohu.com/a/563837772_100287161',
        'https://m.leju.com/sc/house/90147/','https://cd.esf.58.com/esfxq/s865986/jiedu/p4/',
        'https://static.sse.com.cn/bond/bridge2/disclosure/announcement/c/201711/004436_20171124_P14F.pdf#page=107']
 def fix(oid,form,name,h,levels,kind,reason,wall,roof,pitch=0,part=''):
  r=orig[oid];g=r[0]
  tags={'roof:shape':'hipped' if pitch else 'flat','roof:colour':roof,'building:colour':wall,
        '_form':form,'_mode':{9:3,10:2,11:7}[form],'_epoch':3,'_sample':True}
  if pitch:tags.update({'roof:height':pitch,'_skeleton':True})
  update=dict(title=name,height=h,levels=levels,source='estate',kind=kind,tags=tags)
  parts=[oid]
  if part:
   g=g.union(orig[part][0]);assert g.geom_type=='Polygon' and g.is_valid and not g.interiors
   update['ring']=np.round(np.asarray(g.exterior.coords),5).tolist()
   parts.append(part)
   reason+=' 合并相接的南北两片原始轮廓，外边界保持原样。'
   changes[part]=dict(omit='joined',reason='此轮廓与 '+oid+' 共边，依据楼群排布和航拍合并为'+name+'。')
  update.update(reason=reason)
  changes[oid]=update
  notes[oid]=dict(name=name,east=round(g.centroid.x,2),north=round(g.centroid.y,2),height=h,floors=levels,key=key,
       original=[r[2],r[3],r[5],r[6]],basis='小区资料与照片估高',note=reason,links=media,estimated=True,parts=parts)
 for oid in ['w479409320','w479409319','w479409318','w398480329','w398481470']:
  msg='高层住宅两两相连，保留两侧塔身和中部连接。按楼盘资料的 30 至 32 层取 31 层、每层约 3 米。高度指屋面，顶部另有约 4.6 米深棕色构架。实景参考为 2022 年两个角度的航拍，立面和构架尺度为推测。'
  fix(oid,9,orig[oid][2].replace(' ','、'),93,31,'apartments',msg,'#e3bb8b','#9a917d')
 for oid in [f'w68960143{i}' for i in range(1,6)]+[f'w479409{i}' for i in range(322,347,2)]:
  msg='按 18 栋花园洋房的位置和屋顶对应。公开信息有 5+1 和 6+1 两种口径，采用六层、檐口约 17.7 米，加深色坡屋顶至 19.68 米。屋顶开窗与外装按照片推演。'
  fix(oid,10,orig[oid][2],19.68,6,'apartments',msg,'#d7aa85','#674f41',1.98,'' if oid.startswith('w68') else 'w'+str(int(oid[1:])-1))
 fix('w1351225610',11,'天悦府 · 南侧会所',11.3,2,'civic','航拍中南侧转角为浅色低层建筑，空间形态与会所位置吻合。参照邻近洋房和屋顶比例估计两层，主体约 8.5 米，屋脊高差约 2.8 米。名称、用途与尺寸有待进一步核实。','#e0bc98','#745c48',2.8)
 for oid in ('c665304','c3430061','c3430085','c665346','c3429992'):
  reason={'c665304':'H 形轮廓与 12、13 幢极为相似，向南错位约 49 米。两张航拍显示此处为院内绿地和活动场，未见对应的大型楼体。',
          'c3429992':'树冠高度栅格和航拍对应院内景观区，未确认 10 米楼体。',
          'c3430085':'窄条紧邻高层南侧墙体，最窄约 1.3 米，未确认单独建筑。'}.get(oid,'位置紧邻相连的高楼或与楼体突出部分叠合。航拍未确认独立楼体。')
  changes[oid]=dict(omit='displaced',reason=reason+' 保留在原始记录层。')
 # The west-side small structures could be entrance facilities. Keep visible at reduced heights.
 for oid in ['c665254','c665362']:
  changes[oid]=dict(source='rule',height=3.6,levels=0,kind='yes',tags={'roof:shape':'flat','_mode':7},reason='靠近小区通道的小型附属轮廓，未在实景确认多层建筑。暂按一层示意，具体用途未知。')
 assert len(notes)==24
 print('Tianyue',len(changes),'footprints',len(notes),'displayed',len([v for v in notes.values() if len(v['parts'])>1]),'joins')
 register(key,changes,notes)
if __name__=='__main__':tianyue()
