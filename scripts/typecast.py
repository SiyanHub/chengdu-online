"""Compile reusable, quantized, triangulated outlines with proper counters.
Both curved silhouettes and extruded edges come from the OFL Noto CJK subsets
in viewer/fonts. Keep the OFL notices with the artwork.
"""
from signs import character,fontmap,ROOT
from base import *
import struct,mapbox_earcut as ear
from concurrent.futures import ProcessPoolExecutor
import sys
def pack(info):
 char,f,w,d=info
 try:g,adv=character(char,f,w)
 except ValueError:return char,None
 g=s.orient_polygons(s.remove_repeated_points(g.simplify(d),tolerance=.00051))
 coords=[];tris=[];rings=[]
 for h in parts(g):
  st=len(coords);ce=[]
  for ring in [h.exterior,*h.interiors]:
   q=np.rint(np.array(ring.coords)[:-1]*4096).astype('i2')
   coords.extend(q.tolist());ce.append(len(coords)-st);rings.append(len(coords))
  if len(coords)>st:
   t=ear.triangulate_int32(np.asarray(coords[st:],'i4'),np.asarray(ce,'u4')).astype('i4')
   a=np.asarray(coords[st:],'i4')[t.reshape(-1,3)]
   u=a[:,1]-a[:,0];v=a[:,2]-a[:,0];area=u[:,0]*v[:,1]-v[:,0]*u[:,1]
   t=t.reshape(-1,3);t[area<0]=t[area<0,::-1]
   tris.extend((t[area!=0].ravel()+st).tolist())
 assert len(coords)<65535 and len(tris)<65535 and (not tris or max(tris)<len(coords))
 return char,struct.pack('<IHHHH',ord(char),round(4096*adv),len(coords),len(tris),len(rings))+np.asarray(coords,'<i2').tobytes()+np.asarray(tris,'<u2').tobytes()+np.asarray(rings,'<u2').tobytes()
def collect():
 road={label(t) for _,t,k in data('road') if t.get('name') and t.get('highway')not in ('motorway','trunk','track')}
 shops={r[4] for d in read('city/v2/fronts.json').values()for ls in d.values()for r in ls if r[4]}
 bld={o[0] for o in read('city/v2/find/names.json').values()if o[0] and len(o[0])<16}
 abc=set('读零甲乙丙丁旁巷附邮东南西北中园弄大段院栋幢座商住百货公交集团停车地铁出租车站学校办公接待酒店总台大堂配电网络服务中心机场出发到达站售票问询图书馆卫生间街坊')|set(''.join(read('city/v2/precinct/numbers.json').values()))|{chr(i)for i in range(32,127)}|set('云纹入口出门东西南北西府成都巷坊里院邻居书号幢栋座单元厅楼层·（）－、，。、：一二三四五六七八九十鱼茶馆蜀川香火锅酒小吃餐水甜咖啡休闲零售中药房面食蔬果花市鲜便民理发住宿服务便利超旅店烟糖蛋糕包子饭夜宵修补车行社区小区庭花园公寓住宅车库危台阶站地铁街道桥路段村园林绿公厕洗手间人行自行车停放处地上地下停车场列检票口售票厅服务中心东站欢迎乘坐公交出租车客运接送站航班换乘大厅龙抄手文和路建设区牌物流馆馆事')
 places={t[2] for t in read('city/v2/precinct/guide.json') if t and t[2] and len(t[2])<24}
 standard=abc|set(''.join(road|shops|bld|places).replace('∙','·'))
 traditional=abc|set(''.join(shops))
 return standard,traditional
def make():
 from fontTools.ttLib import TTFont
 from fontTools import subset
 start=now();data0,data1=collect()
 # Four rare characters not included in the variable website subsets.
 font=TTFont('raw/NotoSansCJKsc-Bold.otf')
 sub=subset.Subsetter();sub.populate(text='䒴䢺峊飸');sub.subset(font);font.flavor='woff2';font.save('viewer/fonts/rare.woff2')
 res={}
 for f,w,d,chars,id in [('sans',624,.0057,data0,'type'),('serif',756,.0054,data1,'ink')]:
  groups=defaultdict(list);fm=fontmap(f)
  for c in sorted(chars):
   if c in '\t\r\n':continue
   groups[fm.get(ord(c),'')].append((c,f,w,d))
  parts=[x for k in sorted(groups) for x in groups[k]]
  with ProcessPoolExecutor(6) as p:
   result=list(p.map(pack,parts,chunksize=54))
  order=sorted((k,v) for k,v in result if v)
  out=Path('city/v2/'+id+'.bin')
  out.write_bytes(b'TYP1'+struct.pack('<I',len(order))+b''.join(b for a,b in order))
  missing=[k for k,v in result if not v]
  res[f]=dict(glyphs=len(order),size=out.stat().st_size,missing=missing)
  print(f,len(order),out.stat().st_size,'Missing',len(missing),''.join(missing[:60]),round(now()-start,1),'s',flush=True)
 dump('checks/v2/typecast.json',res,True)
if __name__=='__main__':make()
