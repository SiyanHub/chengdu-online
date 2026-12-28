# 成都自然博物馆与东风渠水庭

[正面鸟瞰](../checks/nature/final-frontAir.jpg) ｜ [入口夜景](../checks/nature/final-entrance.jpg) ｜ [中庭翼龙](../checks/nature/final-low.jpg) ｜ [地形沙盘](../checks/nature/final-map.jpg) ｜ [木桥](../checks/nature/final-bridge.jpg) ｜ [玻璃廊](../checks/nature/final-gallery.jpg) ｜ [滨水花园](../checks/nature/final-flower.jpg) ｜ [悬挑水庭](../checks/nature/final-gate.jpg)

从十里店路前的广场登八级台阶，也可沿右侧坡道上行。走进双馆名雨棚下的开口，左边是服务台，前面是四川地形沙盘。绕到沙盘左侧，沿任意一列踏步上到木桥。向右走到桥中段，穿过中庭后方的开口就能顺着玻璃廊上到三层。想看水帘可以直接选择“自然博物馆 · 水庭”，再沿东风渠的花园小径绕一圈。

“观翼手记”借用了沙盘旁的望远镜。靠近沙盘前沿，选择“举起望远镜”，拖动视线找六只悬挂翼龙，对准身体再拍照。键盘可用方向键转动、加减键缩放、F 拍照、Esc 收起。这个找翼龙的玩法为游戏原创。馆内真实的数字望远镜用于叠加地形和自然信息。[北京青年报的竣工探访](https://app.bjtitle.com/8816/newshow.php?did=867540036296033&mood=&newsid=6181085&typeid=5&uid=0)

## 依据与取舍

模型采用米制。可走范围包括室外广场、门厅、公共中庭、木桥、玻璃廊和滨水园路。六座石材展体保留外壳，展厅内部、地下层及文物藏品未建。扶梯按两列固定踏步处理，观光电梯停在首层。现实中的开放、通行和服务以[馆方](https://www.cdmnh.com/)安排为准。

- [Pelli Clarke & Partners 项目说明](https://pcparch.com/zh/work/chengdu-museum-of-natural-history)给出入口大雨棚、木桥、四层玻璃电梯和连接二三层的悬挂玻璃廊等设计关系。模型按这些关系连接步行面。玻璃廊在游戏里保持连续斜坡，实际坡度、踏步数量和门洞宽度仍需实测。
- 体量的屋脊、倾斜方向、幕墙分格和层间关系参照[设计团队发布的图文与图纸](https://www.gooood.cn/chengdu-natural-history-museum-by-pelli-clarke-partners-and-cswadi.htm)和[有方刊载的方案、图纸及建成照片](https://www.archiposition.com/items/20230221020313)。设计说明中的 50,520 平方米为总建筑面积，不能当作外轮廓面积。斜面台阶、石材折线、架空支点、采光顶、舟形木桥和水帘按公开图文推定，未使用设计方的 BIM。
- 花岗岩穿孔板按三组构图、22 个图案变体在着色器中生成。近处能看到错缝、孔口和暗边，远处让孔隙按覆盖率合并，夜间显示背光。图案数量参照[设计团队的穿孔板说明](https://www.archiposition.com/items/20230221020313)，每个孔的位置与形状为程序设计。木桥弧底、栏杆和步面分别建模，玻璃廊朝外可透视，碰撞保留。
- [四川在线的开馆探访](https://sichuan.scol.com.cn/ggxw/202211/58768196.html)和[央广网的现场报道](https://m.cnr.cn/chanjing/wenhua/20221210/t20221210_526090878.html)确认大厅中央的四川地形沙盘和上方翼龙，前者给出六只的数量。翼龙从躯干、翼膜、喙、冠和足部重新造型。翼展、涂色、朝向和吊点由游戏视线推定。服务台参照[大厅服务报道](https://sichuan.scol.com.cn/xwtg/202309/58971124.html)。屏幕、图标和双语字牌由项目字形及地形剖面生成，未引用营业时间或票价。
- [东风渠旁园路](https://www.openstreetmap.org/way/1195258089)与[水体关系](https://www.openstreetmap.org/relation/14370658)以 OpenStreetMap 为平面参照。164 个树位、矮篱、花境、园路宽度、浅水池、座椅和停车线结合场地空间估计。照片和图纸仅用来观察，GLB 不含原图、第三方展品网格或贴图。

## 比例与地形

城市坐标使用项目的东、北、上米制框架，原点经纬度见 [base.py](../scripts/base.py)。场地坐标原点为 `(7520, 2300, 7.06)`，局部 X 轴相对正东转 −135.246058°。入口上平台为局部零高，木桥公共步面为 +10 m，玻璃廊由 +10 m 过渡到 +19 m。城市库给六块展体的粗模高度为 23 至 24 m，与公开剖面表达的层高和起伏存在差异。重建保留公开图纸拟合的屋盖，最高点约 45 m。高度和平台位置均有推定成分。

从导出的石材顶点取水平投影凸包，和相应地图多边形算交集面积除以并集面积。表中 IoU 反映占地范围吻合度，无法衡量立面、楼高、室内精度及逐点误差。两者有共同定位依据，该指标也不能替代独立测量。

| 展体 | 地图轮廓 © OpenStreetMap contributors | 模型最高点相对入口 | 投影 IoU |
|---|---|---:|---:|
| 前场西南 | [17922126](https://www.openstreetmap.org/relation/17922126) | 45.0 m | 0.832 |
| 南侧中间 | [17922127](https://www.openstreetmap.org/relation/17922127) | 40.2 m | 0.876 |
| 滨渠南侧 | [17922128](https://www.openstreetmap.org/relation/17922128) | 43.8 m | 0.888 |
| 滨渠北侧 | [17922129](https://www.openstreetmap.org/relation/17922129) | 39.0 m | 0.870 |
| 入口北侧 | [17922130](https://www.openstreetmap.org/relation/17922130) | 39.0 m | 0.839 |
| 水庭悬挑 | [17922131](https://www.openstreetmap.org/relation/17922131) | 32.1 m | 0.817 |

地图来源与授权见 [OpenStreetMap ODbL 说明](https://www.openstreetmap.org/copyright)及[全城数据说明](../SOURCES.md)。建筑脚本还引用[玻璃廊](https://www.openstreetmap.org/relation/17922124)、[中庭交接部位](https://www.openstreetmap.org/relation/17922125)和[馆体轮廓](https://www.openstreetmap.org/way/1352000124)。加载精模时临时隐藏 15 个冲突粗模，移除精模后恢复其索引。

### 四川地形沙盘

[沙盘脚本](../scripts/nature_relief.py)内置 49 × 43 个采样值。取东经 97.10° 至 108.85°、北纬 25.91° 至 34.48° 的矩形地貌，不描画行政边界。由 [Mapzen Terrain Tiles 的 Terrarium 高程](https://github.com/tilezen/joerd/blob/master/docs/formats.md)双线性插值、九点平均，再按 25 m 量化。颜色按高度分层，纵向放大以便近看川西高地与东部盆地的落差。亮点指向项目原点。桌面尺寸、纵向比例、观察器数量和显示方式为演示设计。

Mapzen Terrain Tiles. GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. [数据署名与说明](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。正常建模只读已存的采样值。单独运行 `python scripts/nature_relief.py` 可联网复算采样并打印十六进制行，不写入原始瓦片。

## 构建与验收

从仓库根目录运行。重建依赖本地 `city/Chengdu_ground.tif`、项目字体和 Python 建模环境。离线审计读取已生成的 `city/v2/places/nature.glb`，需要 Node 和项目的 `gltf-validator`。加 `--city` 还会比对可选全城库 `city/library/solid.zip` 中的 `solid/2_1.json`。精简发布包不用携带这两份全城数据。

```powershell
python -B scripts/nature_build.py
python -B scripts/nature_audit.py --city
```

运行本地 Rust 服务后，把 `VIEWER` 指向包含此地标的全城页面。默认按源码在内存打包。设为 `SOURCE=0` 直接测服务提供的前端包。关闭截图只影响文件输出。

```powershell
$env:VIEWER='http://127.0.0.1:18763/'
$env:SOURCE='0'
$env:SNAP='0'
node scripts/nature_check.mjs
```

GLB 原始文件有 11 个节点、149,274 个三角面，包含 53 处局部光源记录。glTF 校验无错误或警告，8 条提示来自由运行时着色器使用的 UV。脚本独立从网格计数两列各 61 级踏步，并用双面射线检验望远镜站位加 1.64 m 眼高后到每只翼龙躯干的首个命中对象。六条射线均先命中相应翼龙。

观察目标随模型写入 `extras.natureGame`。`start` 为相机站位的地面东坐标、北坐标与世界高度。`targets` 每项为躯干东坐标、北坐标、世界高度和翼展，单位均为米。步行落点数组的第五项则是相对当地地表的偏移，两者采用不同高程基准。

| 自动路线 | 累积步行水平距离 | 核查内容 |
|---|---:|---|
| cross | 213.64 m | 广场到入口、左列踏步、木桥、玻璃廊高端 |
| descend | 196.00 m | 从高位视点下行，经木桥回广场 |
| ramp | 80.33 m | 入口右侧坡道 |
| edgeway | 173.54 m | 前场树池至水庭 |
| galleryloop | 50.01 m | 二层木桥与侧廊 |
| gardenloop | 383.04 m | 园路与滨水支路 |
| tableloop | 37.77 m | 绕沙盘一周 |
| stairs2 | 63.46 m | 右列上行、左列下行 |

路线调用浏览器中实际步行控制器和碰撞查询，分段终点允许误差 0.12 m。另由 Playwright 向页面发出 W、S 键，验证前进约 1.84 m 后被沙盘阻挡并能后退。测试使用桌面浏览器，关闭动态交通和行人。以上结果不代表实体手机操作、真人试玩或实地测绘验收。

## 观翼手记

![望远镜对焦](../checks/nature/wing-city-pc-1264-focus0.jpg)

沙盘提供固定观察位。目标的空间位置与翼展从六只展品模型中读取。观察时，鼠标右键的方向与街上环顾相同，也可按 WASD、方向键或直接拖动画面。方位箭头指向还未记录的翼龙。远处的目标可以用滚轮拉近。按 F 或快门后，从当前三维帧中央裁取照片，按每只的最佳分数保存在当前浏览器。点右上角的本子可导出整页，再拍一轮时保留已有照片。

| 实拍手记 | 窄屏手记 |
| --- | --- |
| ![六张实拍](../checks/nature/wing-city-pc-1264-book.jpg) | ![触控模拟](../checks/nature/wing-city-tap-390-complete.jpg) |

取景判定见 [Rust](../src/wing_watch.rs) 和 [JavaScript 兼容实现](../viewer/next/wingWatch.mjs)。脚本 [wing-watch.mjs](../scripts/wing-watch.mjs) 通过鼠标或触控输入操作同一镜头，涵盖中途退出恢复、重复拍摄、集齐、导出和重载。每次带引擎的测试还对照 324 组方向、俯仰和视口参数。实拍分数来自自动对准，不能代表玩家体验。测试在隔离浏览器配置中运行，不修改已有个人记录。
