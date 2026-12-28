# 编号住宅与街角近景

这些位置保留地图的米制平面和逐栋编号，用可撤销的地点模型补足楼层、立面和庭院。地图数据 © OpenStreetMap contributors，来源和授权见 [SOURCES.md](../SOURCES.md)。只读取已有城市库、项目缓存和公开资料。没有住户数据、室内测绘、个人门牌、实际监控点、进出路线或挂牌信息。窗内颜色和夜间亮灯随机生成。茶座、招牌、门头和景观设施用来体验街区，不能据此判断现场业态、通行权限或住宅状况。

## 华润二十四城一期

项目位于成都成华区。12 个独立可选网格对应 [OSM 一期地块](https://www.openstreetmap.org/way/573406767) 内的 1 至 12 栋。没有找到可核实的逐栋竣工高度或立面施工图，也没有使用测绘级门窗坐标。模型保留 12 栋原始轮廓，楼号及原始 ID 对照见[采样脚本](../scripts/resblock_source.py)。逐栋核对结果保存在本地 `checks/resblock/assets24.json`。

### 建模依据

- [华润置地 2009 年报，PDF 第 11 页](https://www.hkexnews.hk/listedco/listconews/sehk/2010/0423/ltn20100423562.pdf#page=11) 用于核对项目年代、外观和一期已建项目用地约 75,747 平方米。地图地块面积约 65,475 平方米，两个面积口径存在差异。使用项目资料中的红褐色和浅色对比，实际饰面颜色未经现场校准。
- [物业资料公开摘录](https://www.dcbbs.com/p-30874.html) 给出 11 栋住宅、22 个单元、首层架空及独立的二层商业 12 栋，并列出三组庭院。分组为 1、4、7 栋，2、3、5、6、8 栋，9、10、11 栋。另有[同类转载](https://m.dcbbs.com/p-31089.html)，不重复计为独立证据。[元拓工程介绍](https://www.adtomall.cn/news-4201) 也给出 11 栋 32 层住宅、Art Deco 造型与三组庭院。[石河子大学相关研究](https://lwtj.shzu.edu.cn/openfile?dbid=72&lwsing=b373cc7b45413ccd1576de42d24cb9c0&objid=54_57_50_49_50#page=27) 可交叉核对庭院布局。
- [行业调研资料公开摘录](https://m.dcbbs.com/p-42518.html) 提及约 3 米层高、5.3 米大堂、劈开砖与石材。涉及多个组团，不能据此断言各栋完全相同。[奥雅项目介绍](https://www.aoya-hk.com/index.php?a=show&c=index&catid=17&id=68&m=content) 只参考景观组织。文库资料限公开检索可见的文字摘录，未获得原始完整图纸。没有把网页图片、销售图、商标贴图或住址明细打包进场景。

### 从层数到高度

11 栋住宅均无直接楼高或楼层标注。依项目资料采用含架空层共 32 层的解释，在 5.3 米入口空间上布置 31 排窗，按 3 米层距推至 98.3 米主屋面，楼梯机房等增加 3.84 米，模型最高点 102.14 米。部分房产平台另用 33 层口径，资料无法确认是否另计架空层，若多一个标准层，主屋面估算会差约 3 米。每栋分两个单元是由总数均分的假设。外墙分段、飘窗、阳台、空调位、窗帘、栏杆、机房、街角入口、两处茶席及三组庭院按原有建筑和树点间空地搭建。窗户使用着色器表现窗格与室内深度，不提供真实房间。

| 栋号 | 原始批量模型高度（米） | 新模型最高点（米） | 适用范围 |
| --- | --- | --- | --- |
| 1 至 4 | 89.10、95.10、79.00、82.16 | 102.14 | 均保留原有基底 |
| 5 至 8 | 70.90、79.30、87.60、18.30 | 102.14 | 8 栋既有估算明显偏低 |
| 9 至 11 | 72.60、82.40、87.30 | 102.14 | 三组庭院之一 |
| 12 | 59.69 | 10.24 | 按二层商业演绎 |

12 栋原始地图类型为住宅，项目说明支持单列商业。已知轮廓两层约 1,822 平方米，小于资料里的商业总面积约 6,172 平方米。尚无依据划分其余商业，因此只调整该栋，保留外围建筑和原始档案。

### 跨源重影核查

取未进入当前城市库的 CBMF 原轮廓 c501581、c501580、c501839、c501976 与 1、2、7、9 栋作对照。分别计算质心差，分量中位数为向东 33.29 米、向南 28.24 米。逐个留出对照点后，另外三个对照点估计的偏移均能唯一匹配被留出的楼栋。偏移只用于诊断，不搬动任何原始轮廓。

将该偏移应用到候选原轮廓后，以候选自身面积作分母，其与最佳楼栋的交叠比例在 80.19% 至 100% 之间，逐个留出时最小约 79.50%，与其余候选楼栋无交叠。对应 CHRUC 预计算屋顶面积占比在原位为 0 至 34%，在匹配楼栋上为 71 至 100%。先排除有人工校正、楼层标签和名称的候选。复核后仅在该地点可见时隐藏以下七个重影。

| 保留的楼栋 | 暂时隐藏的 CBMF 原轮廓 |
| --- | --- |
| 3 | c501567、c501582 |
| 5、6、8 | c501711、c501712、c501808 |
| 10、11 | c501944、c501981 |

另组 c1647790、c1647816、c1647820 按同一偏移的交叠为 0%、0%、33.23%，全部保留。共同传感器、时相、建筑投影和空间聚集均可能带来相关误差。以上结果只适用于这一地块，不能推为城市总体精度。复核算法见[住宅模型脚本](../scripts/resblock_base.py) 的 `verify_site`，结果保存在本地 `checks/resblock/registration24.json`。

### 复现与检查

在仓库根目录使用项目 Python、依赖、现有字体、本机浏览器与配套全城库。重建还需要本地 `checks/resblock/source24.json` 及共用工具读取的 `checks/skyline/source.json`，公开代码仓库未附地理快照。仅重新抽取快照才需要原始 OSM、CBMF、CHRUC 特征及地形缓存。执行 `python -B scripts/resblock_source.py` 可重取快照。默认从保存的快照重建。

```powershell
python -B scripts/resblock_gardens.py
python -B scripts/resblock_preview.py --baseline courtyards tower-eight street
python -B scripts/resblock_preview.py
python -B scripts/resblock_tea.py
python -B scripts/resblock_tea.py --touch
python -B scripts/resblock_audit.py --visual
node scripts/resblock_entry.mjs
```

- [旧模型](../checks/resblock/old-courtyards.jpg) 与[新模型](../checks/resblock/courtyards.jpg) 同机位对照。另见 [8 栋](../checks/resblock/tower-eight.jpg)、[窗与阳台](../checks/resblock/balcony.jpg)、[门廊](../checks/resblock/gate.jpg)、[门厅夜景](../checks/resblock/porch-night.jpg)、[沿街商业](../checks/resblock/street.jpg)。
- 渲染验收 `viewer24.json` 共 13 个机位。复测地点可见、不可见、再次可见，依次有 19、0、19 个原始网格段临时折叠。12 个编号和七个重影均可还原。每次预览通过本机候选页面临时加载当前源码，可用环境变量 `VIEWER` 指定本机候选页面。
- [桌面键盘](../checks/resblock/keyboard-0-sip.jpg) 和 [390 × 844 触控模拟](../checks/resblock/touch-1-sip.jpg) 各测日夜两个座位，核对入座、啜饮、归杯、起身后落点与原位置完全一致。触控测试使用浏览器模拟，未验证实体手机。
- `resblock_entry.mjs` 直接打开已打包的本机全城页面 `http://127.0.0.1:18761/next/index.html`，可设置环境变量 `VIEWER` 切换页面。依次访问 106、107、108 后按 G，三个落点均无水平移动，108 可直接按 F 落座，喝茶后按 F 返回原位。本轮以 `http://127.0.0.1:18763/` 测试，结果保存在 `entries-resblock24.json`。
- 文件 `city/v2/places/resblock24.glb` 共 12,967,528 字节，257,823 个三角形。glTF 校验零错误、零警告，12 条信息为程序化窗户使用的 TEXCOORD_0 没有绑定常规贴图。移除该地点引用或停用地点覆盖即可还原。原始 ZIP 内容未改动。

### 同机位近景

8 栋改造前

![8 栋原始体块](../checks/resblock/old-tower-eight.jpg)

8 栋按资料估高，补入窗格、阳台、庭院及屋顶

![8 栋新模型](../checks/resblock/tower-eight.jpg)
