# 成都东站与站前街区

在站点列表选「成都东站」，按 G 可到西广场。沿中轴经过西进站口、三道踏步和高架候车厅，可以步行到东广场。入口和候车区可供虚拟漫游，安检流程、检票权限、列车时刻、商户经营、地下交通和车站疏散路径均不在模拟范围内。

## 位置与尺度

- 坐标系与全城相同，单位为米。站心取局部东、北坐标 `7247, -3169`，换算 WGS84 为东经 104.138891°、北纬 30.631190°。沿站房由西往东的轴线相对正东顺时针转 22.22°，按站房轮廓及 26 条股道校正。下文 x 正方向为东广场，y 正方向为北侧站台。
- 本地瓦片 `2_-1` 中，[OSM 屋面轮廓](https://www.openstreetmap.org/way/1409671014) 的最小旋转外包矩形约 450.3 × 207.4 米。按[开站报道](https://news.sina.com.cn/o/2011-05-07/045022420863.shtml)采用 445.8 × 204 米，并参照报道的高架候车层 380 × 150 米和 24 米层高。报道写建筑高度 39 米，[施工探访](https://news.sina.com.cn/c/2010-12-01/055018421836s.shtml)记东西站房屋面标高 40.5 米，[车站资料汇编](https://zh.wikipedia.org/wiki/成都东站)记总高 40.9 米。原始资料未统一测量基点。模型取檐口约 39 米，中心起拱至 40.9 米，站名字架另计。这是多来源折中，未取得竣工图。
- 西广场取模型海拔 507 米为局部零点，东广场和候车层抬高 10.1 米。铺地外缘逐渐接回项目 DEM。西入口的阶梯、室内柱网、商业夹层、入口标牌、铺地图案和灯光参照照片重建，位置和形式均有简化。东站下方的 DEM 明显低于周边，平台和站台高度需过渡到现有铁路、道路表面，不代表现场测量值。
- [车站设计访谈](https://news.sina.com.cn/o/2011-05-03/051022395407.shtml)及[建筑照片](https://www.ballestametal.com/ko/chengdu-east-railway-station-ballesta.html)用于对照屋檐、四组青铜面具造型支柱、单索玻璃幕墙与竹编遮阳板。[天窗报道](https://news.sina.com.cn/o/2010-12-05/054618433773s.shtml)与[施工探访](https://news.sina.com.cn/c/2010-12-01/055018421836s.shtml)支持八道南北向曲线和 42 米柱距。屋顶站名为本地 Noto 字形近似，英文采用较新的 [CHENGDUDONG 标识](https://chinafortravelers.com/guides/chengdu-east-railway-station/)。
- 站内参考[铁路方面的进站说明](https://m.thepaper.cn/newsDetail_forward_29465427)、[候车室照片](https://commons.wikimedia.org/wiki/File:Interior_of_Chengdu_East_train_station_Hall_20161122.jpg)及[四川在线实拍](https://sichuan.scol.com.cn/ggxw/202308/58953299.html)。北侧 A 区、南侧 B 区采用 2–25 号检票口示意排布。蓝色座椅、闸机、服务台、商业夹层为静态模型。

## 来源轮廓与避让

地标载入时根据 GLB 节点的 `replaces` 逐个隐藏对应的原始三角面。离开加载范围或切回原始图层后恢复。下列编号使用项目约定的 `w`、`r` 和 `c`，分别为 OSM way、OSM relation 和 CBMF 轮廓。未修改原始瓦片。

| 局部 | 来源和处理 |
| --- | --- |
| 站房和雨棚 | `w1409671014–w1409671019`、[南棚 r17923600](https://www.openstreetmap.org/relation/17923600)、[北棚 r17923599](https://www.openstreetmap.org/relation/17923599) 由详细站房及两侧钢桁架雨棚替换。雨棚内侧给现有两座落客高架留出净空。 |
| 广场 | 西侧 `w1306728436`、`w1306728437`、`w1306728445`、`w1306728446` 四处顶棚按图上中心和宽度重绘。参照[西广场航拍](https://www.sohu.com/na/465356491_116237)和[东广场外景](https://hotels.ctrip.com/hotels/5795151.html)，对照原始模型，把西侧 37 个、东侧 10 个无名 CBMF 体块替换为铺地、绿化、栏杆及换乘设施。仅限 [east_square.py](../scripts/east_square.py) 的显式编号。对镜头外的细小设施与后续翻新仍有不确定性。 |
| 龙之梦酒店群 | `w653532345`、`w1357151800`，[酒店位置](https://www.longemonthotels-chengdu.com/about/3)及[幕墙外景](https://www.canny-elevator.com/cases/show-508.html)控制朝向。酒店资料和[实地参访](https://www.schxmvc.com.cn/info/2475/35107.htm)仅能确认 42 楼餐吧。[高楼迷社区索引](https://gaoloumi.cc/forum.php?mod=viewthread&tid=3279867)第 108、260 项给出主楼和瑞峰酒店尺寸，模型约取 191、161 米，仅作估计，未确认实际结构层数。北侧公寓酒店暂估 100 米。入口和裙楼遮罩 `c1714682`、`c505491`、`c1639476`、`c1639528`、`c1639551`、`c1639573`、`c1639579`、`c1639618`。 |
| 鹏瑞利 | `r10750250`、`w776174896`。按[开发商 A 地块介绍](https://www.perennialholdings.com/cn/properties/china/ch-perennial-international-health-medical-hub.html)采用两幢相连的地上 6 层建筑，参考[街区外观](https://www.prlmyg.com/h-nd-144.html)估高约 27 米。旧图层东楼标注为 25 层，仍可切回查看。 |
| 其他街区建筑 | 综合楼 `w503095760` 沿用已有估高 17.68 米。汽车客运站 [r17923624](https://www.openstreetmap.org/relation/17923624) 取地图标注的 16 米，[斜柱与门厅参考](https://travel.ifeng.com/c/8MO3sK7RMjC)。南侧 `r17923625` 保留原体块。 |

## 站场与列车

按现有路网中心线在 y=0 的横截面核对 26 条到发线，两侧加中间岛式站台合计 14 座。南北各布置四排接触网门架，立柱落在股道间隙。导线、灯位、候车区域、设备与静态车组为示意。列车采用程序化几何，未使用下载模型或照片贴图。

| 从西向东序号 | 轨道 | 局部 y 范围 |
| --- | --- | --- |
| 5 | [w680645058](https://www.openstreetmap.org/way/680645058) | 127–327 米 |
| 15 | [w503095773](https://www.openstreetmap.org/way/503095773) | −327 至 −127 米 |
| 21 | [w666854782](https://www.openstreetmap.org/way/666854782) | 127–327 米 |

每组八辆车。节点 `eastTrain` 保存上表序号，`rail` 保存来源，`interval` 保存范围。序号用于场景管理，不代表铁路调度编号。

原始俯瞰可见小型楼块直接横跨站场股道。检查范围限于 `-155 < x < 171`、`227 < |y| < 521`，只选用无名的 `cbPublic` 记录。将每座楼的实际 GLB 三角形投影求并集，与原始 `rank=10` 线路求最短距离。61 个面与中心线相交，另 10 个距中心线不超过 1.683 米。按 2.2 米的模型避让距离逐号列入 [east_yard.py 的 CONFLICTS](../scripts/east_yard.py)，保留道路、高架、OSM 建筑及有名称的记录。该距离是显示取舍，不能用作铁路工程限界依据。

## 复核方法

从项目根目录执行 `.venv/Scripts/python.exe -B scripts/east.py` 仅生成 `city/v2/places/east.glb`。依赖与其他地标相同的地形缓存和项目字体。若保留了原始道路缓存和瓦片，可用以下命令独立复核站场名单。

```powershell
.venv/Scripts/python.exe -B -c "import sys; sys.path.insert(0,'scripts'); from east_yard import audit_conflicts; audit_conflicts()"
```

## 本地页面实测

最终模型占 8,443,828 字节，约 23.7 万个三角形。六个视角都从本地运行页面直接截图，包含原有道路、邻楼和车站。可查看[鸟瞰](../checks/east/aerial.jpg)、[西广场](../checks/east/west.jpg)、[东进站口](../checks/east/east.jpg)、[候车厅](../checks/east/hall.jpg)、[站台与列车](../checks/east/rail.jpg)和[夜景](../checks/east/night.jpg)。

桌面浏览器使用应用的步行碰撞检测，以 0.095 米为步长沿上文车站局部轴线移动。下列试走未跳过碰撞，均无脚本错误。距离表示游戏模型内的通行范围，未在现场或真机手机复核。

- 沿 y=0 从 x=−350 米走到 +311.01 米，再折返至 −337 米，全程最大单步抬升或下降约 0.18 米。
- 南北方向第一次沿 x=+2.12 米测试，在距中心约 48.7 米处遇到检票口立柱。改走相邻过道，沿 x=−2.35 米从候车厅分别往南、往北走到 |y|=98.52 米，两条路径均可到达高架落客区边缘。

本地网址后可附加 `?walk=6922.991,-3036.643,112.22,8,.4,55` 复核西广场，或 `?walk=7534.905,-3286.609,292.22,7,.88,74` 复核东进站口。候车厅视角为 `?walk=7176.317,-3159.57,124.22,7,17.57,61`。
