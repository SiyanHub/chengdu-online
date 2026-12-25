from buildings import *
# x east, n north, orbital distance, bearing of camera position from south, pitch above ground, target offset
spots=[
 ['春熙路 · IFS',1480,-256,1130,-38,23,101],
 ['天府广场',0,0,1130,13,43,18],
 ['天府熊猫塔',2753,543,900,42,24,122],
 ['金融城双塔',-100,-8287,840,66,26,78],
 ['环球中心',-277,-9799,1210,47,34,32],
 ['安顺廊桥',1926,-1732,153,73,17,9],
 ['宽窄巷子',-1150,757,940,-42,49,6],
 ['武侯祠 · 锦里',-1605,-1242,970,40,44,10],
 ['成都东站',7247,-3169,1580,-30,45,25],
 ['东郊记忆',5469,1256,1110,30,47,13],
 ['四川大学 · 望江',1703,-2986,1750,15,48,13],
 ['熊猫基地',6911,9238,2630,-27,54,10],
 ['天府国际机场',36843,-38733,6720,-41,56,18],
 ['双流国际机场',-11113,-11047,5360,30,56,16],
 ['兴隆湖',2306,-28798,3450,-40,40,16],
 ['成都东软学院',-44819,25735,1190,2,43,14],
 ['青城山',-47794,27641,5790,45,38,0],
 ['都江堰景区',-43612,38270,3950,22,42,0],
 ['西岭雪山',-85200,4590,16540,80,35,0],
 ['长城园 · 住宅',-1103.5,-156.74,375,44,32,32],
 ['成都市域',-11000,11000,251000,0,80,0],
 ['绿地蜀峰 · 在建',8763,-5888,960,-33,18,183],
 ['中海天府中心 · 在建',2051,-25322,945,43,19,155]]
def main(trial=False):
 grid=raster('h');limit,dists=bounds()
 places=data('bld_places')+data('places')
 places+=[['天府双塔',-100,-8287,'金融城双子塔','w475895964'],['339 电视塔',2753,543,'天府熊猫塔','w1346091164']]
 seen=set();db=[]
 for n,x,y,eng,oid in places:
  key=(n,round(x/500),round(y/500))
  if key in seen or not n or len(n)>60:continue
  seen.add(key);db.append([n,x,y,eng])
 dump('city/search.json',db)
 regions={}
 for name,g in dists.items():
  p=[v for v in places if v[0]==name and g.covers(s.Point(v[1:3]))]
  if len(p):
   x,y=p[-1][1:3]
  else:x,y=g.representative_point().coords[0]
  regions[name]=[round(x),round(y),round(float(g.area/1e6),2)]
 tiles1={k:[n,bridges,pix] for k,n,bridges,pix in read('checks/detail.json')}
 if trial:
  b=[[f.stem,len(read(f)),0,{}, {},0] for f in Path('city/buildings').glob('*.json')]
 else:b=read('checks/buildings.json')
 for k,count,n,*r in b:
  if k in tiles1:tiles1[k].extend([count,n])
 for a in tiles1.values():
  if len(a)==3:a.extend([0,0])
 district_stats=sum((Counter(r[4]) for r in b),Counter())
 src=sum((Counter(r[3]) for r in b),Counter())
 number=sum(r[1] for r in b)
 verts=sum(r[2] for r in b)
 print('counts',number,'triangles',verts,'heights',src,'districts',sum(district_stats.values()))
 print('places',len(db),regions)
 obj={'tileSize':T,'origin':ORIGIN,'heightDatum':H,'crs':CRS,'districts':regions,'districtCounts':district_stats,'spots':spots,'sourceCounts':src,'sources':SOURCES,'entries':number,'triangles':verts,'tiles':tiles1,'area':round(limit.area/1e6,2),'aerial':Path('checks/sat.json').exists(),'stamp':read('cache/osm.json')['timestamp']}
 dump('city/index.json',obj)
 # Small relief grid for target heights before local GLBs arrive, little-endian decimetres relative to H.
 small=hview=grid[::4,::4]
 np.rint(small*5).astype('<i2').tofile('city/elevation.bin')
 dump('city/elevation.json',[L,U,128,small.shape[1],small.shape[0],5])
 if trial:return
 dump('checks/counts.json',{k:v for k,v in obj.items() if k not in ('spots','tiles')},True)
if __name__=='__main__':main('trial' in sys.argv)

