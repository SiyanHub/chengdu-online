"""D and E areas. Campus plan numbers control position and orientation.
Floor count and construction are approximate. No personal or occupancy data.
"""
from scholar import *
from nsu_core import gallery
from gardengrade import path
from nsu_meadow import bench, campus_light
LIMESTONE=0xA09B88;CLAY=0xAC5046
ELEV=3.452
PLUM=0x803437
def bay(p,g,door,height=4,solar=False,stone=True,numbers=False,flat=False,grade=None,f=ELEV,crimson=CLARET,roof=2.62):
 z=grade if grade is not None else p.base(g,.242)
 t=p.wing(g,height,f,z,door,False,dorm=True,stoneEnds=stone,pv=solar,red=crimson,roof=roof,shrink=.434,wide=True,boards=(door,)if numbers and door>=0 else (),flat=flat)
 return z,t
def detail_mall(p,a,b,z,f,n,door=False,shade=False):
 s=Side(p,a,b,p.rng)
 bays=max(2,round(s.L/4.313))
 l=s.L/bays
 for j in range(n):
  h=z+j*f
  s.slab(s.L*.5,.798,h+.276,s.L,.856,.418,0xAA3236 if j>0 else CLARET,CLEAR,METAL)
  s.slab(s.L*.5,.814,h+.558,s.L,.866,.184,PLASTER,CLEAR,METAL)
  for i in range(bays):
   x=l*(i+.5)
   if not j and door and abs(x-s.L*.5)<3.21:continue
   s.front(x,.832,h+1.129,l-.244,.889,0xBCC0B2,CLEAR,SECURE,True)
   s.box(x,.856,h+1.529,l-.298,.123,.087,PLASTER,CLEAR,METAL)
   for r in [-1,1]:
    s.slab(x+l*.39*r,.831,h+f*.535,.224,.944,f,PLASTER,CLEAR,METAL,False,False)
   if i%3==1:
    s.box(x,.663,h+2.966,1.028,.511,.59,0x839797,BLANK,METAL)
    s.front(x,.962,h+2.967,.982,.569,0xBEBCAC,CLEAR,COIL,True)
   if shade and i%4==0:s.awning(x,.843,h+2.368,2.637,.419,CLARET)
def new_area(m):
 # Real structure conspicuous between the south lakeshore road and D-12.
 p=College('e2')
 p.section('E2 · 沿草坪红白色长廊及屋面设备',BRICKGREY)
 g=(23.52,-49.761,37.449,-.49)
 z=p.base((23.52,-49.761,112.21,-.49),.216)
 for idx,(bounds,door) in enumerate([(g,3),((38.2,-14.732,98.31,-.468),2),((98.476,-49.851,112.29,-.635),1),((48.723,-49.85,98.476,-35.84),0)]):
  l,b,r,t=bounds
  p.wing(bounds,4,3.669,z,door,False,False,False,pv=True,roof=1.862,red=REDWOOD,shrink=.29,wide=True,boards=(3,)if not idx else ())
  corners=[(l,b),(r,b),(r,t),(l,t),(l,b)]
  detail_mall(p,corners[door],corners[door+1],z,3.669,4,True)
 for x,y,X,Y in [(22.227,.118,39.192,.118),(22.266,-50.215,39.911,-50.215),(97.576,-50.112,114.331,-50.112),(97.617,.138,114.336,.138)]:
  p.stonewall((x,y,X,Y),z-1.924,z+17.389,1.185,0xA59B7F,SHALE)
 for s in [Side(p,(21.596,-49.103),(38.954,-49.103),p.rng),Side(p,(113.633,-.517),(96.424,-.517),p.rng)]:
  s.slab(8.631,1.201,z+8.014,8.192,1.052,15.94,0xB8AF99,BLANK,SHALE)
  for floor in range(4):
   s.front(8.631,1.226,z+2.171+3.669*floor,5.743,1.912,GLAZE,glass_dye(p.rng)[1],TRIPLE,True)
   s.slab(8.631,1.464,z+1.056+floor*3.669,6.137,.377,.241,RED,CLEAR,METAL)
 p.section('E2 西侧小广场与步道',MARBLE)
 shade=sh.union_all([path([(17,.21),(14,-7),(17,-20),(13,-32),(18,-49)],4.116),sh.Point(15.493,-24.16).buffer(4.637),sh.Point(15,-7.81).buffer(3.471),sh.box(13.7,-28.56,24,-21.612),sh.box(21,-51.18,64.17,-48.113)])
 yard=sh.union_all([sh.box(37.38,-47.685,98.497,-13.743),sh.box(39.369,-52.685,46.419,-45.344)])
 drape(p,shade,.193,0xD5CCB9,CLEAR,MARBLE)
 drape(p,yard,.178,0xABA69C,CLEAR,MARBLE)
 p.gdn.clear(60,-24,106.21,54.99)
 for h in [-39.57,-8.21,-18.6]:
  for x in ([9.33,20.742]if h< -30 else [9.499,18.237]):
   p.gdn.tree(x,h,6.642,2.246,0)
 for x in [39.457,72.361,93.225]:
  for y in [-32.501,-17.355]:
   if x<41:continue
   p.gdn.tree(x,y,5.699,2.162,0)
   campus_light(p,x+1.825,y,p.surface(x+1.825,y)+.191)
 for y in [-16.11,-36.883]:
  bench(p,18.713,y,p.surface(18.713,y)+.133,pi/2)
 p.output(m,'成都东软学院 E2',[],4,anchor=(33.05,-25.127),remark='校园图在大草坪东侧标出 E2。红白外廊、屋面蓝色板阵列参考校方影像，尺寸、层数和院落布局为估计。')
 p=College('e5')
 p.section('E5 · 主校区图北侧增补轮廓',BRICKGREY)
 # OSM parking is older. Do not change the source feature.
 z=p.base((-9.664,188.96,110.64,231.56),.211)
 for i,g in enumerate([(-9.212,188.76,6.639,231.159),(6.792,188.736,94.948,202.732),(6.791,217.612,94.962,231.178),(95.037,188.771,110.579,231.281)]):
  a,b,c,d=g
  bay(p,g,[3,0,2,1][i],4,solar=i==2,stone=True,numbers=i==1,grade=z,roof=2.25)
 drape(p,sh.box(6.632,202.693,95.02,217.64),.171,0xAAABA4,CLEAR,MARBLE)
 p.gdn.clear(50,210,121,43.9)
 p.output(m,'成都东软学院 E5',['c1040516'],4,remark='校园导览图在北侧标出 E5，旧版地图仍显示为停车场，公开建筑轮廓缺失。楼体采用导览位置与同区建筑特征外推，置信度低。')
 p=College('e1');p.section('E1 · 东侧窄楼',BRICKGREY)
 bay(p,(336.97,140.83,347.71,237.622),3,height=3,stone=True,numbers=True,flat=True)
 p.output(m,'成都东软学院 E1',[],3)
 p=College('e3');p.section('E3 · 运动场北侧',BRICKGREY)
 bay(p,(263.78,-74.673,346.827,-60.741),2,height=3,stone=True,numbers=True,roof=2.731)
 p.output(m,'成都东软学院 E3',['c1043251'],3)
def quarters(m,codes):
 # Keep each cluster separate, including the four western U-shaped fingers
 # and communal courtyard between entrances. The road drives right into D11.
 rows=[
  ('d1',['c1041051',6817,6775,6815,6758,'c1041087',6745,6734],[
   (261.81,137.682,277.73,247.267,3),(277.95,232.148,329.74,247.212,2),(277.97,178.423,324.672,193.724,0),(277.953,137.713,328.414,152.27,0),(319.5,219.013,329.73,231.972,1)]),
  ('d2',[6703,6705,6654,6666],[
   (262.53,15.123,277.86,102.358,3),(278.135,84.914,328.464,102.393,2),(278.035,45.91,310.341,60.113,0),(311.88,15.11,328.431,82.533,1),(278.062,15.124,302.663,27.291,0)]),
  ('d3',[6646,6645,6619,6614,6595,6630,6598],[
   (262.37,-33.776,276.75,10.37,3),(276.926,-2.712,328.468,10.369,2),(277.011,-37.254,315.87,-22.142,0),(316.018,-30.376,328.75,-2.987,1)]),
  ('d5',[6568,6531,6567,6424,6420,6439],[
   (26.05,-143.89,38.196,-84.26,3),(38.35,-98.974,69.928,-84.239,2),(38.362,-144.327,72.815,-126.47,0),(43.8,-119.976,59.36,-105.984,1)]),
  ('d6',[6353,6391,6406,6313,6273,6287,6272,6338],[
   (52.091,-235.325,104.824,-222.017,0),(89.494,-221.896,104.884,-174.383,3),(58.159,-188.264,89.295,-174.267,2),(46.953,-221.863,59.67,-202.845,3)]),
  ('d7',[6549,'c1043258'],[
   (153.235,-83.782,220.456,-68.039,2),(154.34,-118.206,169.95,-84.14,3)]),
  ('d8',[6410,6411],[
   (172.91,-133.872,226.32,-118.244,0),(192.303,-118.008,208.213,-84.336,1)]),
  ('d9',[6361],[
   (130.136,-168.541,207.838,-153.494,2),(130.214,-202.313,150.269,-168.717,3),(163.48,-199.237,182.861,-168.727,1),(193.132,-202.036,207.771,-168.745,1)]),
  ('d10',[6277],[(132.72,-233.145,222.833,-210.634,0)]),
  ('d11',[6749,6772,6737],[(144.653,150.004,236.87,167.542,2),(221.136,128.834,236.861,149.849,1),(142.835,112.411,220.456,129.739,0),(187.675,140.223,204.135,149.888,3)]),
  ('d12',[6711,6712,6700],[(145.695,19.067,166.922,88.925,3),(167.091,19.033,205.995,34.389,0),(181.643,34.532,205.988,68.838,1),(174.23,76.336,230.252,92.573,2),(220.346,19.139,238.323,76.158,3)])]
 for code,ids,boxes in rows:
  if code not in codes:continue
  p=College(code)
  green=code in ['d11','d12','d6']
  four=4
  for i,bounds in enumerate(boxes):
   gi=bounds[:4];door=bounds[-1]
   p.section(code.upper()+' · 单元 '+str(i+1),22)
   # Separate wing datums avoid buried plinths when the site slopes.
   z,t=bay(p,gi,door,height=four,solar=code in ['d7','d8','d10']and not i,stone=not green or i%2,numbers=not i,flat=green,f=3.391 if green else 3.485,crimson=0x834339 if green else 0x8C2F2E)
   if green and not i:
    l,b,r,Y=gi
    if r-l>Y-b:p.stonewall((l+7.24,b-1.746,l+7.24,Y+1.647),z-1.967,t+1.826,1.024,LIMESTONE)
    else:p.stonewall((l-1.837,b+4.319,r+1.723,b+4.319),z-2.667,t+1.676,1.106,LIMESTONE)
  p.output(m,'成都东软学院 '+code.upper(),ids,four,kind='dormitory',remark='按学校平面图、公开建筑轮廓与相邻道路推断外包尺寸。四层为近似值，阳台、空调和窗格为同类建筑的示意布局。')
def run():
 m=GLB();new_area(m);publish(m,'nsueast')
 m=GLB();quarters(m,('d1','d2','d3','d11','d12'));publish(m,'nsunorthd')
 m=GLB();quarters(m,('d5','d6','d7','d8','d9','d10'));publish(m,'nsusouthd')
if __name__=='__main__':run()
