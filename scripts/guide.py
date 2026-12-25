from base import *
from urllib.parse import quote
from html import escape
import datetime
stats=read('checks/districts.json');cat=read('city/index.json')
url='http://127.0.0.1:18761/'
table=''
for region,d in sorted(stats.items(),key=lambda e:-e[1]['records']):
 line=[cat['districts'][region][2],d['records'],d['mapped'],d['housing']-d['mapped'],d['housing'],d['satellite']/d['records']]
 table+=f'<tr><th><a href="{url}?area={quote(region)}">{escape(region)} ↗</a></th>'+''.join(f'<td>{v:,.2f}</td>' if i==0 else f'<td>{v:.1%}</td>' if i==5 else f'<td>{v:,}</td>' for i,v in enumerate(line))+'</tr>'
gallery=''
for fn,loc,sub,qs in [
 ('apartment','长城园 10 幢','地图标注 22 层，推算高 67.1 米','?spot=19'),
 ('home','住宅图层','绿色为地图标注，橙色为数据集推断','?spot=19&layer=home'),
 ('housing','可编辑的街区','Blender 渲染，143 个建筑及分部对象','Models/Chengdu_Housing.blend'),
 ('place5','安顺廊桥','81 米三孔桥与两层楼阁，桥宽和檐口为近似值','?spot=5'),
 ('place3','金融城双塔','两座塔楼各高 218 米，外网为示意纹理','?spot=3'),
 ('place4','新世纪环球中心','主体与玻璃拱顶分开建模','?spot=4'),
 ('place2','天府熊猫塔','组合地图中的塔身、观景层和塔尖分部','?spot=2'),
 ('place21','绿地蜀峰 · 在建','2026 年 11 月外框 90 层施工示意','?spot=21'),
 ('place22','中海天府中心 · 在建','按 2026 年 9 月进度估算，单独成层','?spot=22'),
 ('pick','逐栋查阅','查看楼高依据、图源编号与坐标','?spot=0'),
 ('place15','成都东软学院','校区水系、建筑和青城山麓','?spot=15'),
 ('sat','卫星地表','2021 年 Sentinel-2 年度合成影像','?spot=15&layer=sat'),
 ('place18','西岭雪山','保留山地起伏，竖向比例为 1','?spot=18'),
 ('source','楼高依据','检查遥感、层数换算和资料标高的分布','?spot=15&layer=source'),
 ('place20','市域全景','远景先加载地形，拉近后加载建筑','?spot=20')]:
 assert Path('checks/'+fn+'.jpg').exists(),fn
 link=url+qs if qs.startswith('?') else qs
 action='打开工程' if not qs.startswith('?') else '进入三维'
 gallery+=f'<article><a href="checks/{fn}.jpg"><img src="checks/{fn}.jpg" alt="{loc}" loading="lazy"></a><div><a class="out" href="{link}">{action} ↗</a><h3>{loc}</h3><p>{sub}</p></div></article>'
page="""<!doctype html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>成都 Online · 城市与住宅</title>
<style>
*{box-sizing:border-box}body{background:#f1f3ef;color:#163932;margin:0;font:15px/1.7 "Microsoft Yahei UI",system-ui,sans-serif}main{max-width:1480px;margin:auto;padding:0 5%}a{color:#086653;text-decoration:none}a:hover{text-decoration:underline}nav,section,.stats,header{display:flex;align-items:center;justify-content:space-between;gap:24px}nav{border-bottom:1px solid #cbd7d2;padding:23px 0}nav strong{font-size:21px}nav span{font-size:14px;color:#65746e}nav a{margin-left:22px}header{padding:38px 0}h1,h2,h3,p{margin:0}h1{font-size:clamp(28px,4vw,58px);line-height:1.3;font-weight:700;letter-spacing:-.04em}h2{font-size:26px;line-height:1.5;margin:0 0 8px}p,aside{color:#50675f}header p,aside{margin-top:12px}a.btn{display:inline-block;background:#0c6955;color:#fff;font-weight:600;padding:14px 23px;border-radius:8px;white-space:nowrap}.hero{display:block;width:100%;border-radius:15px}.stats{padding:22px 0 32px;border-bottom:1px solid #cbd7d2;margin:10px 0 44px}.stats span{font-size:13px;color:#62776e}.stats b{display:block;color:#143a30;font:600 clamp(20px,3.1vw,39px)/1.3 system-ui;letter-spacing:-.03em}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:21px 18px;margin:22px 0 46px}article{border-radius:12px;overflow:hidden;background:white;box-shadow:0 4px 12px #3248390a}article div{padding:15px 17px 20px}article img{display:block;width:100%;aspect-ratio:1.683;object-fit:cover}article p,.out{font-size:13px}.out{float:right;line-height:30px}article p{margin-top:5px}section{align-items:flex-start;border-radius:14px;padding:28px 32px;background:#133d36;color:white;margin:30px 0 45px}section p,section aside{color:#dae6d8}section div{flex:1}section a{display:block;color:#c5ebcc;padding:9px 0;border-bottom:1px solid #ffffff2e}section a:first-child{padding-top:0}section h2{margin-bottom:10px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:14px;text-align:right;font-variant-numeric:tabular-nums;margin:20px 0 10px}th,td{padding:10px 13px;border-bottom:1px solid #d6ded9}th:first-child{text-align:left}thead th{color:#476b5e;font-weight:500;background:#e4eae3}tr:hover{background:#fff}footer{border-top:1px solid #cbd7d2;margin-top:40px;padding:24px 0 42px;color:#596d67;font-size:13px}aside{font-size:13px}section p{font-size:14px}article h3{font-size:17px}
@media(max-width:1000px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}nav span{display:none}section{display:block}section div:last-child{margin-top:24px}}
@media(max-width:640px){main{padding:0 4%}.grid{grid-template-columns:1fr}nav a{margin-left:10px;font-size:13px}nav strong{font-size:17px}nav{gap:8px}header{align-items:start;flex-direction:column;padding:25px 0}.stats{display:grid;grid-template-columns:1fr 1fr}section{padding:22px}}
</style></head><body><main>
<nav><strong>成都 Online</strong><span>本地三维工程　 / 　2026.12.24</span><div><a href="#gallery">实景对照工具</a><a href="#data">区市县</a><a href="README.md">说明</a></div></nav>
<header><div><h1>成都，逐栋看</h1><p>从天府广场到西岭雪山。每个模型单位对应 1 米，保留市域的真实距离和地形起伏。</p></div><a class="btn" href="http://127.0.0.1:18761/">进入三维成都　↗</a></header>
<a href="checks/IFS.jpg"><img class="hero" alt="春熙路三维模型实机画面" src="checks/IFS.jpg"></a>
<div class="stats"><span><b>14,333.5</b>市域面积 · 平方公里</span><span><b>1,928,701</b>建筑轮廓与分部记录</span><span><b>1,710,312</b>住宅类记录 · 含用途推断</span><span><b>969</b>地形分块 · 每边 4,096 米</span></div>
<h2 id="gallery">先从一个街区开始</h2><p>图片均来自本地模型，单击可看原图。首次启动或电脑重启后，请在同一文件夹里双击「打开成都三维模型.cmd」。</p>
<div class="grid">GALLERY</div>
<section><div><h2>原始数据与模型文件</h2><p>城市以楼体和分部为主。98.67% 的建筑记录采用遥感估高，楼房可能错位或遗漏，外墙与窗格为示意。要看某栋住宅的依据，切换住宅图层，点选楼体。可分别导出单栋或 512 米街区。</p><aside>内存有限时，优先使用三维浏览器或打开两份小型 Blender 工程。整城模型有 60,769,929 个三角形，导入可能需要大量内存。</aside></div>
<div><a href="Models/Chengdu_Housing.blend">长城园与周边 · Blender</a><a href="Models/Chengdu_Centre.blend">中心区与金融城 · Blender</a><a href="Models/Chengdu_All.glb">成都全市 · GLB　3.48 GB</a><a href="city/Chengdu_buildings.gpkg">逐栋轮廓与属性 · GeoPackage</a><a href="SOURCES.md">数据来源与精度说明</a></div></section>
<h2 id="data">20 个区市县</h2><p>按轮廓中心统计，单击区市县名跳转。<a href="区市县建筑统计.csv">打开统计表 ↗</a></p>
<div class="scroll"><table><thead><tr><th>区市县</th><th>面积 km²</th><th>建筑及分部</th><th>地图标注住宅类</th><th>推断住宅类</th><th>住宅类合计</th><th>全部记录中遥感估高占比</th></tr></thead><tbody>TABLE</tbody></table></div>
<aside>住宅类含宿舍等，剔除带父建筑编号的分部。记录数不能直接换算成楼栋数或住户数。没有完整的现状房屋清册，无法计算实际覆盖率。</aside>
<footer>© OpenStreetMap contributors · Geofabrik · CBMF · 3D-GloBFP · CNBH-10 m · Copernicus DEM · ESA WorldCover 2021　<a href="SOURCES.md">完整署名与处理记录</a></footer>
</main></body></html>"""
Path('成都模型预览.html').write_text(page.replace('GALLERY',gallery).replace('TABLE',table).replace('实景对照工具','模型预览'),encoding='utf8')
