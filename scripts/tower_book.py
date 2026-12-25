"""Manually reviewed identities and height references for Chengdu.
Use published heights only after checking the project name and relative
street / podium layout. Never use the nearest research point as a join.
Units m. The façades and some tower-to-wing assignments remain interpretations.
"""
from base import *
from conservation import revise,proof
from stock import stock,manual
import sys
from functools import lru_cache
ct=read('research/cvu-links.json')
dataurl='https://doi.org/10.17632/6572d94szh.1'
rows=read('research/tower-notes.json')
source={'taikoo':'https://www.swireproperties.com/zh-cn/media/press-releases/2012/20120724/',
 'hotel':'https://pyarchitects.com/detail.php?project=1',
 'rf':'https://www.rfchina.com/product.aspx?pid=134&type=14',
 'rf1':'https://www.cabep.com.cn/2200/11365/198773',
 'incity':'https://www.ly-jz.com/main/detail-tabid-15-aid-57.html',
 'in2':'https://www.doka.com/cn/news/news/yintai',
 'huazhi':'https://www.aedas.com/sc/project/huazhi-plaza/'}
notes={};log={}
@lru_cache(maxsize=12)
def lookup(k):return {r[1]:r for r in stock(k)[0]}
@lru_cache(maxsize=12)
def original(k):return {r[1]:r for r in read('city/buildings/'+k+'.json')}
def tower(key,oid,title,kind,h,f,links,note,study=None,colour='',est=False):
 o=str(oid) if not isinstance(oid,int) else 'w'+str(oid)
 r=lookup(key)[o];g=r[0];ref=original(key)[o]
 assert not r[4] or h>r[4]
 assert 2.35*f<=h<=6.7*f
 assert o not in notes
 sources=[ct.get(str(v)) or source.get(v) or str(v) for v in links]
 if study is not None:
  src=rows[study]
  assert abs(src['height']-h)<=.06,(study,h,src)
  sources.append(dataurl)
 assert all(u.startswith('https://') for u in sources)
 assert sources
 tags={'roof:shape':'flat'}
 if colour:tags['building:colour']=colour
 basis='CVU 高层建筑中心资料' if links and str(links[0]) in ct else '公开项目资料'
 if est=='office':basis='高层建筑中心按楼层估计'
 if est=='project':basis='按同组塔楼与层数推算'
 if est=='identity':basis='建筑参数与区位推定'
 if est=='wing':basis='同一项目的塔楼参数'
 desc=f'{basis}，{h:g} 米，{f} 层。{note}'
 notes[o]=proof(key,'evidence' if est else 'doc',title,h,f,desc,kind=kind,tags=tags)
 log[o]=dict(name=title,east=ref[10],north=ref[11],height=h,floors=f,key=key,original=[ref[2],ref[3],ref[5],ref[6]],research_name=rows[study]['skname'] if study is not None else '',basis=basis,note=note,links=sources)
def centre():
 t='0_0'
 tower(t,605339166,'时代 1 号','office',172,40,[11087,991],'原图只给出了商用轮廓，按东大街芷泉段两座命名楼宇的资料重建。',58,'#6a98a7')
 tower('1_0',605339167,'时代 8 号','office',172,40,[15662,991],'保留原图轮廓，按同组另一栋东南侧的命名楼宇校对。',42,'#7294a6')
 tower(t,653498818,'华敏 · 翰尊国际大厦','office',164.8,45,[3036],'楼名与华兴正街相符。原图的上段高度与公开资料有冲突，15 米底座保持独立。',30,'#849cad')
 tower(t,653685132,'群光广场 · 成都群光君悦酒店','hotel',166,37,[3069,'hotel'],'位于群光广场 36 米裙房之上。酒店与商场层数按全楼口径标记。',72,'#8a7972')
 tower(t,653498842,'银石广场','office',153,38,[16806],'参考红星路三段与春熙路站出入口的相对位置推定。保留 15 米下部轮廓。',2,'#8ca1a7',est='identity')
 tower(t,653506947,'成都睿东中心 · Pinnacle One','office',200,47,[15291,'taikoo'],'东大街北侧睿东中心内唯一标有 47 层的塔身。研究表的点位未直接用于定位。',57,'#6c858e')
 tower(t,651930366,'仁恒置地广场 · 写字楼','office',179.9,40,[12429,1170],'按英文别名 Yanlord Landmark Office Tower 与仁恒置地西侧的办公楼对应。',93,'#859a97')
 tower(t,651930367,'仁恒置地广场 · 辉盛阁','hotel',164.9,40,[12430,1170],'按原图英文名与仁恒置地东侧公寓对应，数据库和原图层数有两层差异。',50,'#9eaaa7')
 tower(t,658954040,'恒大华置广场 · 写字楼','office',194.4,36,[23686,2363,'huazhi'],'提督街 99 号。按建筑组南部两栋的相对层数与平面识别。',91,'#839c9e',est='wing')
 tower(t,658954037,'恒大华置广场 · 瑞吉酒店','hotel',143.7,29,[23687,2363,'huazhi'],'与南部 29 层酒店对应。',90,'#858e89',est='wing')
 for oid,tag,ref,study in [(658954038,'西',23689,71),(658954039,'东',23688,68)]:
  tower(t,oid,'恒大华置广场 · '+tag+'侧住宅塔','apartments',190.7,53,[2363,23688,23689,'huazhi'],'同组两栋住宅高度相同。按东西方位称呼，资料未用来推断楼号。',study,'#cfbd9f',est='wing')
 tower(t,663042249,'富力中心 · 丽思卡尔顿酒店','hotel',175,42,[15663,'rf','rf1'],'顺城大街 269 号，办公与酒店竖向组合。地上 72 米切分沿用原始分部。',88,'#819499')
 tower(t,662830849,'富力公馆','apartments',160,47,[16682,'rf'],'项目西南侧原图标为 49 层，按同组公寓资料推定。',37,'#c9bca8',est='identity')
def south():
 t='0_-2'
 tower(t,484309769,'成都银泰中心 · 华尔道夫酒店','hotel',220,51,[15636,984,'incity','in2'],'主楼层数有不同口径，塔身按高层建筑中心的 51 层示意，部分项目资料计作 52 或 56 层。',46,'#7899a6')
 for o,name in [(484309771,'北'),(484309772,'东')]:
  tower(t,o,'成都银泰中心 · '+name+'侧写字楼','office',171,39,[984,35348,35349,'incity'],'该高度为数据库根据楼层推计，两座写字楼按方位标记。',colour='#7d999c',est='office')
 for o,name in [(484309773,'西'),(484309768,'东')]:
  tower(t,o,'成都银泰中心 · 南排'+name+'侧公寓','apartments',158,46,[35347,984,'incity'],'两个轮廓均有 46 层标注。采用同组住宅的数据库估高，单体对应关系有待确认。',colour='#b2a292',est='project')
 t='0_-3'
 tower(t,657848058,'通威国际中心','office',169,40,[16495],'天府大道中段 588 号。中文、英文楼名和层数与原记录相符。',39,'#7aabb6')
 for oid,tag,study in [(657848070,'西侧',69),(657848071,'东北',67),(657848072,'东南',80)]:
  tower(t,oid,'希顿国际广场 · '+tag+'塔','office',165.8,37,[1169,16626,16628],'天府大道中段同组两栋办公塔和一栋酒店塔。三座资料高度相同，按方位区分，未指定酒店所在塔。',study,'#a5b6b5',est='wing')
def record():
 centre();south()
 area=sorted({r['key'] for r in notes.values()})
 print(len(notes),area)
 revise(notes)
 dump('research/tower-book.json',log,True)
 local=read('research/estates.json') if Path('research/estates.json').is_file() else {}
 dump('city/v2/references.json',{**log,**local})
if __name__=='__main__':record()
