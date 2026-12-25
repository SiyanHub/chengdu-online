"""Evidence hierarchy at the east side of the Wuhou Yulin renewal project.
Keep raw source levels and survey geometries in the original model.
"""
from tianyue import register,inputs
from edition import YULIN
from base import read
from pathlib import Path
import shapely as sh
import numpy as np
from yulin_fit import proj
key='0_-1'
main='https://news.ifeng.com/c/8hzNXzAaZao'
renew=[main,'https://sichuan.scol.com.cn/ggxw/202112/58378994.html','https://www.thepaper.cn/newsDetail_forward_16049124','https://cbgc.scol.com.cn/news/6538170']
huayu=['https://m.fang.com/esf/cd/3_511345796.html','https://cd.zu.anjuke.com/fangyuan/4885878893421577','https://cd.zu.anjuke.com/fangyuan/4812178738421766',main]
def go():
 old={a[1]:a for a in inputs(0,-1)}
 notes={}; fix={}
 def case(oid,title,h,levels,kind,mode,form,col,basis,desc,links,src='estate',inferred=True):
  a=old[oid];g=a[0]
  tags={'roof:shape':'flat','roof:colour':'#968f88','building:colour':col,'_form':form,'_mode':mode,'_epoch':2 if mode!=2 else 1,'_sample':True}
  fix[oid]=dict(title=title,height=h,levels=levels,kind=kind,tags=tags,reason=desc,source=src)
  notes[oid]=dict(name=title or oid,east=round(g.centroid.x,2),north=round(g.centroid.y,2),height=h,floors=levels,key=key,
       original=[a[2],a[3],a[5],a[6]],basis=basis,note=desc,links=links,estimated=inferred,parts=[oid])
 for oid in sorted(YULIN):
  a=old[oid]
  assert a[6]==7 and abs(a[3]-21.7)<1.1
  reason='地图标注 7 层，按层数估高。临街花箱、窗格和首层商铺参考街区改造照片，不代表实测商店位置或在营业的店铺。'
  if oid=='w1346161298':reason+=' 西山墙的玉林字样、挑檐、折角窗与楼板位置参照同方向公开照片校正。'
  case(oid,a[2],a[3],a[6],a[7],2,19,'#e0d2bd','地图层数与当地实景',reason,renew,a[5],False)
 # The common 20-level value conflicts with both a photograph and several listings.
 # Do not turn the tentative order into official building/unit numbers.
 v=[-554.496,-3091.928,17.638,1.614,2.011,811.924]
 for end,storeys,fh in [(17,33,3.06),(20,30,3.38),(19,29,3.10),(21,27,3.12)]:
  oid='w11934548'+str(end)
  a=old[oid];h=round(fh*storeys,2)
  assert a[6]==20 and a[5]=='floor'
  d=proj(v,[*a[0].centroid.coords[0],h])
  msg='同一组四座住宅的地图记录均为 20 层。楼盘公开信息列举了 27、29、30 和 33 层。高低关系与玉林东路远景互相参照，当前轮廓暂配 '+str(storeys)+' 层，平均层高约 '+str(fh)+' 米。楼号对应及高度未获竣工资料确认。'
  case(oid,'华宇·蓉国府 · 住宅',h,storeys,'apartments',3,22,'#cbc8bd','小区资料与远景推算',msg,huayu)
  notes[oid]['image_estimate_px']=np.round(d,1).tolist()
 case('w1193454751','大陆国际',116.,29,'commercial',4,0,'#4b6774','公开楼高资料','公开办公楼资料约 116 米，地上 29 层，标准层高约 4 米。地图轮廓约 1515 平方米，与资料所述标准层面积约 1500 平方米接近。',['https://wap.centanet.com/cd/xiezilou/loupan/02821005328.html','https://www.dongchengob.cn/','https://www.focus.cn/a/1067280373_121484367'],'local',False)
 case('w1346165953','华宇·蓉国府 · 写字楼',124.,31,'office',4,0,'#647988','办公楼资料与占地推算','靠人民南路的两座大楼，按标准层面积约 1326 平方米和地图占地将较大一座视作办公楼，楼宇资料称 31 层、标准层高 4.2 米。按平均 4 米计入模型，楼型匹配、层高与总高均待核实。',['https://www.cdryrgf.cn/index.html','https://chuang.cdcyl.org.cn/web-sys-park-920',huayu[0]])
 for oid,h,f in [('w1346166045',18.74,5),('w1346166046',12.,3)]:
  case(oid,'玉林中学 · 教学建筑',h,f,'school',7,27,'#b95d3d','轮廓、遥感与街景推算','沿用已有高度线索，参考街区实景重建立面砖柱、玻璃门窗及栏板。仅外观示意，楼内空间和用途未核实。',renew,'photo')
 for oid,h,f in [('c1714674',6.81,2),('c1714676',4.35,1)]:
  case(oid,'玉林东路 · 沿街附属建筑',h,f,'cbEducation',7,27,'#b65c3a','街区实景比例推算','原有遥感推高遮住了公开影像中可见的沿街住宅，按校区沿街低层建筑与围挡的外观调整。小体量边界存在偏差。',renew,'photo')
 for oid in ['c4181004','c4180707','c1638873','c4180611','c4197010','c4197169','c1639146','c491770','c4197260']:
  fix[oid]=dict(omit='displaced',reason='华宇·蓉国府的六栋主楼另有大型地图轮廓。分类影像和公开楼栋数未支持这一相邻独立住宅或办公塔楼，暂作错位重影，原始图层保留。')
 fix['c1639425']=dict(omit='displaced',reason='玉林东路此处的遥感轮廓越出校地并压入路面，原位未见建筑分类像元。校地内有形态相近的沿街轮廓。')
 register(key,fix,notes)
 print('Yulin',len(fix),len(notes))
if __name__=='__main__':go()
