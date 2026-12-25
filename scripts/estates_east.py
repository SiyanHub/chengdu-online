"""Photographic massing by compound. Heights below are inferences, not surveys.
Original rows remain in city/buildings and in the per-object reference book.
"""
from tianyue import register,inputs
from pathlib import Path
from base import dump,read
import numpy as np
import shapely as sh
import json
def change(key,items,extra):
 orig={b[1]:b for b in inputs(*map(int,key.split('_')))}
 notes={};changes={}
 for item in items:
  name,h,floors,oids,form,wall,roof,links,msg=item
  for oid in oids:
   g,_,oldtitle,oldheight,mn,src,lvl,kind,pt,t=orig[oid]
   assert not mn and not lvl and src in ('grid','cb','rule','match')
   alt=h.get(oid,h[None]) if isinstance(h,dict) else h
   tags={'roof:shape':'flat','roof:colour':roof,'building:colour':wall,'_form':form,'_mode':3,'_epoch':2,'_sample':True}
   changes[oid]=dict(title=name,height=alt,levels=floors,kind='apartments',tags=tags,reason=msg,source='estate')
   notes[oid]=dict(name=name,east=round(g.centroid.x,2),north=round(g.centroid.y,2),height=alt,floors=floors,key=key,
       original=[oldtitle,oldheight,src,lvl],basis='公开楼层与轮廓推算',note=msg,links=links,estimated=True,parts=[oid])
 for oid,reason in extra.items():
  assert oid in orig and oid.startswith('c') and not orig[oid][6]
  changes[oid]=dict(omit='displaced',reason=reason+' 候选仍保留在原始图层。')
 register(key,changes,notes)
 print(key,'labels',len(notes),'extra',len(extra))

def jinjiang():
 name='锦江城市花园'
 media=[
  ['https://gy.esf.58.com/esfxq/s339821/ceping/','https://m.fang.com/esf/cd/8_1020148386.html'],
  ['https://cd.zu.anjuke.com/fangyuan/4843203576996867','https://m.fang.com/zf/cd/8_1020144539.html','https://ysfp.com.cn/fangyuanliebiaoxiangqing/635830'],
  ['https://cd.zu.anjuke.com/gfangyuan/4854383909871618','https://m.fang.com/esf/cd/8_1025175998.html','https://ysfp.com.cn/fangyuanliebiaoxiangqing/624109']]
 why=[
  '该期楼盘资料称 9 栋 34 层，现可对应到 8 处大型轮廓，含连体形状，未确认各轮廓对应楼号，沿用地图边界。',
  '小区资料称该期有 6 栋，地图中对应 6 处大型轮廓。公开资料的典型总层数为 34 层。',
  '小区资料称该期有 7 栋 34 层高楼，地图中对应 7 处大型轮廓。']
 msg='这些建筑原先缺少层数。按小区典型值推算 34 层，平均层高约 2.90 米，屋面高度约 98.6 米。无逐楼竣工资料，外观参照二期入口和相邻楼体估计。'
 items=[]
 for j,(a,b) in enumerate([(894,902),(902,908),(908,915)]):
  oids=['w'+str(459228000+i)for i in range(a,b)]
  items.append((name+'一二三'[j]+'期 · 住宅',98.6,34,oids,21,'#979b9d','#878b8a',media[j],why[j]+msg))
 extra={'c3369240':'位于一期院落中心，2024 土地分类在此轮廓内未给出建筑像元。疑为相邻主楼的错位投影。',
        'c3369234':'靠近一期西侧高楼，投影与主楼外沿邻近，分类图中只约 14% 重合建筑，向北移动 9 米后不足 1%。',
        'c3369152':'一期南侧的两小片相接轮廓，近邻高楼且轮廓内建筑分类占约 25%，视为可能的重复投影。',
        'c3369278':'跨越院落西北角和北侧道路方向的长条轮廓，局部与西侧住宅屋面影像重合。未确认独立高楼，暂视为偏移投影。',
        'c1626464':'二期南侧狭长轮廓，分类图中未识别为建筑。','c1626558':'二期西南角近路狭长轮廓，分类图中未识别为建筑。',
        'c3369344':'二期院内狭长轮廓，建筑分类占约 17%，紧靠斜向主楼，暂视为错位投影。'}
 change('2_-2',items,extra)
def poly():
 name='保利心语上府 · 住宅'
 links=['https://cd.esf.fang.com/loupan/3211192308/photo/','https://cd.zu.anjuke.com/fangyuan/4837195454376974','https://cd.zu.anjuke.com/fangyuan/4874017732239369']
 msg='该小区公开资料有 32、33 层等口径。对照入口照片和楼群，五处主体采用典型 32 层。西侧两座保留遥感高度，另三座原始估高不足 37 米，按每层 3.05 米推算。立面参考上府入口照片，逐楼层数及精确外形未核实。'
 oids=['w'+str(i)for i in range(1350939699,1350939704)]
 h={None:97.6,oids[-2]:98.25,oids[-1]:99.13}
 extra={'c667588':'位于院内绿地，分类图中未识别为独立楼体，形状与北侧公寓相仿。',
        'c3426529':'沿东排住宅的狭长重影，延伸方向与主楼相同，分类图中未见分隔。',
        'c3426662':'东排住宅外沿的狭长重影，与相邻主楼相接，暂视为偏移投影。'}
 change('-1_-3',[(name,h,32,oids,20,'#cba67d','#998d80',links,msg)],extra)
if __name__=='__main__':
 jinjiang()
 poly()
