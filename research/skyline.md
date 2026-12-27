# 成都高层建筑核对与三处近景

本轮独立查看全市建筑库、在建工程快照和细化地标。模型的水平单位和高度单位均为米。以下所有数值分开标注来源。只有现场测量或有测量口径的竣工资料才能支撑实测精度，本轮没有开展现场测量。

## 实际渲染

| 本地全城入口 | 外观 | 进入步行后 |
| --- | --- | --- |
| OPPO 成都研发中心 · `?spot=102` | ![新川塔楼](../checks/skyline/oppo.jpg) | ![双转门和雨棚](../checks/skyline/oppo-entry.jpg) |
| 成都世茂大厦 · `?spot=103` | ![世茂夜色](../checks/skyline/shimao-night.jpg) | ![猛追湾横街入口](../checks/skyline/shimao-entry.jpg) |
| 沙湾世纪空间 · `?spot=104` | ![沙湾四塔](../checks/skyline/shawan.jpg) | ![连廊仰望](../checks/skyline/shawan-entry.jpg) |

[新川夜景](../checks/skyline/oppo-night.jpg) · [世茂日景](../checks/skyline/shimao.jpg) · [沙湾塔冠](../checks/skyline/shawan-crown.jpg) · [沙湾双塔夜景](../checks/skyline/shawan-night.jpg)

## 基线和最高对象

核查脚本逐条读取本地 `city/library/solid.zip`，不展开整库。2026 年 12 月的这一版共有 918 块、1,913,575 条楼体及分部。取最高点相对局部基准达到 150 米的记录，共 264 条。其中 94 条已由本轮之前的细化模型覆盖，包括电视塔 87 条、IFS 四塔、交子双塔和香格里拉酒店。再扣除 12 条从空中起算的上部分部，留下 158 条待归并。这个数字仍含同楼分段，不能用作楼栋数。相邻地名只帮助筛选，确认楼址还要比对轮廓、地块和道路。

| 本地模型对象 | 模型中的高度 | 独立核对及范围 |
| --- | ---: | --- |
| 绿地蜀峰、中海天府中心 | 400、365 | `Construction.glb` 中标注的 2026 年 11 月、9 月施工快照。中海楼板只到约 320 米，上方为当前模型中的核心筒等构件。468 和 489 是规划值。没有把这几项计为已竣工楼高。 |
| 天府熊猫塔 | 339 | 含天线的广播电视塔，几何最高点 339。对应[四川在线报道](https://sichuan.scol.com.cn/ggxw/202108/58250628.html)。 |
| 成都 IFS 一号、二号塔 | 各 247 | [一号塔](https://www.skyscrapercenter.com/building/chengdu-international-finance-square-tower-1/9252)、[二号塔](https://www.skyscrapercenter.com/building/chengdu-international-finance-square-tower-2/9253)均为 247 米。模型额外含约 0.352 米屋顶灯。 |
| 沙湾世纪空间东侧双塔 | 各 243.9 | 本轮前未做精模的最高两条落地记录。钢结构资料与地图基本一致，下面说明同地块其余部分。 |
| 东方希望天祥广场两座塔 | 各 219 | [CTBUH 年度报告第 7 页](https://www.skyscrapercenter.com/research/CTBUH_ResearchReport_2016YearInReview_Chinese.pdf#page=7)与[项目技术资料](https://www.doka.com/cn/references/Tianxiang_square)均指向 45 层、219 米。两条地图外轮廓周长约 191.8 和 192.4 米，接近工程资料所列约 191.55 米。 |
| 交子双塔 | 各 218 | [交子公园金融商务区](https://www.cdjrc.com/news/722.html)项目高度与模型一致。模型装饰边缘最大约 218.23 米。 |

这是按本地数据得到的高点清单。它不代表当前成都所有建筑的竣工排序。原始资料跨越不同年份，楼高、构筑物最高点和施工进展不宜混排。

## 三处地标的对位与取舍

### 新川 OPPO 成都研发大楼

[地图总轮廓 w1212154634](https://www.openstreetmap.org/way/1212154634)位于梓州大道辅路西侧，面积约 2,290 平方米。分部 w1406512188 至 w1406512192 合并后与总轮廓吻合，实际遮罩只含这五段。原层数 34、40、48 乘默认层高形成 108.8、128、153.6 米的阶梯。

[建筑师发布的照片和平面图](https://www.giannibotsford.com/projects/oppo-research-development-headquarters-tower/)给出 42 层，能辨识两端双转门、长边各六组成排窗带和交错塔冠。[施工配套资料](https://www.chimsen.com/cn/case/details/post-97.html)列 1 号楼 206 米、42 层，[高层建筑数据库](https://www.skyscrapercenter.com/building/oppo-headquarters/30287)也给出 206 米。主楼最高段因此增加 52.4 米。南北轮廓方向由西南侧商业区与东南方向公园对照判断。

模型在原包络内还原凹入和出挑，退台间距、较低窗带高度、幕墙分格、设备和大堂均按外观推定。[明日巴适公园](https://www.openstreetmap.org/way/1436936198)边缘按地图边界与周边楼体裁切，林带树位为示意。邻近商业楼与资料中的 2 号楼尚未逐部核实，未替换。

### 猛追湾世茂大厦和 52+ 商业

[世茂集团项目页](https://www.shimaogroup.com/html/yewu/sy/20180911/277.html)与[52+ 商业介绍](https://www.shimaogroup.com/smlist/wap_view.php?aid=278)均给出猛追湾横街 99 号，照片可见高塔、转角竖字和西侧低层商业。地图[世茂茂御中心地块](https://www.openstreetmap.org/way/727119938)内，w695763872 是 2,177 平方米的折线塔身，w695763873 是紧邻的楔形商业楼。南侧玉锦湾住宅属于另一地块。

[世茂股份项目介绍](https://www.shimaoco.com/mobile/business.aspx?id=449&type=12)列建筑高度 188 米。该站本次可通过检索读取文字，直接访问遇到证书错误，形体使用集团页核对。[酒店报道](https://www.sohu.com/a/387445703_438273)也称 188 米。[赢商网的项目报道](https://cj.sina.com.cn/article/detail/1834507152/378332)将酒店列在 32 至 43 层。此前 60 层换算的 225 米下调 37 米。总层数仍缺乏统一依据，未在模型中填入确定值。

西侧裙楼原始 54.24 米为遥感混合估值。开发商照片中的可见立面高度、楼层带和约 1.5 万平方米商业体量支持低层裙房判断，模型采用约 23 米的外观推定，单独标记为 `photo`，未计入项目高度校正。夜间窗灯、商铺橱窗、门厅和设备为推定。

### 沙湾老会展原址的世纪空间

[荟展新城](https://www.openstreetmap.org/way/889116395)东侧双塔 w1272169025、w1272169026 与[杭萧钢构施工记录](https://hxss.com.cn/newsshow/4724.html)对应，主塔标高 243.9 米，跨度最大 24 米的连廊钢构单元高 3.65 米，提升至约 184 米，48 至 51 层有相向悬挑。[同期报道](https://m.thepaper.cn/newsDetail_forward_23333931)说明同组两座西翼塔楼各约 199.9 米。西翼的 w1441645724 与 w1360901732、w1441645726 与 w1441645725 分别拼成一座塔，合并前后外形相同。

施工方列地上 65 层，[华西都市报](https://e.thecover.cn/shtml/hxdsb/20240112/206976.shtml)列 61 层。模型采用项目总高，对标准层带做近似排布，保留两个层数口径。连廊的弧形外包按两塔最小净距约 19.84 米与跨度资料拟合，桥体宽度、沿高分格、机电布置及反面情况尚待核实。[汇唐灯光设计提交的实景及设计图](https://sdj.alighting.com/design/show/5264.html)支持圆角塔身、横明竖隐幕墙、发光冠部、桥底旋转星点图案和裙房飘带。灯点为静态程序几何，项目内未嵌入原始图片。

商业裙楼 w1360901703 在原库中已扣除四塔。对七个分部做平面并集后与原始商业轮廓吻合。裙楼沿用旧库估高 22.4 米，按施工方记录划分五层，立面曲线及入口为推定。楼下高程格网有明显局部凹陷，四塔与裙房共用外沿每约 5 米采样的中位值，约为工程相对高度 −4.557 米。首层饰面适应地形，保留原地形数据。这避免两塔桥端出现高差，不能用作工程标高。

## 仍待核实的对象和独立数据

158 条记录中 54 条源自 CBMF，40 条为匹配转用。南湖世纪 1 期、南湖国际社区南区和北区、南湖锦苑分别有 6、19、2、5 条，最高是 w1352577661 的 196.16 米。它们空间集中，且可能共用估高误差。楼盘房源描述缺乏逐栋对位，不能按同一个层数批量修改。学校 w729995060、w729995063 高达 151.54、126.86 米，与[学校介绍](https://intl.jpgzx.com/environment.aspx?t=9)所描述的立体教学、屋面活动平台和地下场馆明显不协调，应按教学楼、公寓和分部逐栋查证。

- [GlobalBuildingAtlas 论文](https://essd.copernicus.org/articles/17/6647/2025/)描述了以 PlanetScope 影像和 168 个地区机载激光雷达训练的高度产品。它可用于较早已建片区的辅助排异，轮廓经过多源融合，估高也受影像时间影响。不能直接作为独立实测。[项目仓库](https://github.com/zhu-xlab/GlobalBuildingAtlas)对普通 LoD1 和高度产品标注 CC BY-NC 4.0，另有单独的 ODbL 轮廓。未将这些数据混入本地模型。
- [NASA NSIDC 的 ICESat-2 ATL03 v7](https://nsidc.org/data/atl03/versions/7)提供单光子的经纬度、时间和 WGS84 椭球高。可优先检查是否有轨迹同时覆盖大平屋顶和开阔地面，在同一垂直基准、同一时段内做屋顶和地面相对高度差。轨迹稀疏，建筑边缘混合、树冠和多层屋面都可能误导结果。本轮没有下载光子数据，也未确认某栋楼恰有可用轨迹。

## 复现和验收

需配套的本地全城库和地理快照。下列命令在工程根目录通过已有 Python 环境运行。照片只用于核对外观，不需要联网重建。

```powershell
.venv/Scripts/python.exe -B scripts/skyline_scan.py
.venv/Scripts/python.exe -B scripts/skyline_oppo.py
.venv/Scripts/python.exe -B scripts/skyline_shimao.py
.venv/Scripts/python.exe -B scripts/skyline_shawan.py
.venv/Scripts/python.exe -B scripts/skyline_audit.py
.venv/Scripts/python.exe -B scripts/skyline_preview.py
```

- `checks/skyline/source.json` 是可独立重建三组模型的局部轮廓、道路和小片高程快照。可选的 `skyline_source.py` 与 `skyline_context.py` 只有在原始缓存仍在时才可重新提取。地图数据 © OpenStreetMap contributors，详见项目 [SOURCES.md](../SOURCES.md)。
- `baseline.json` 保留本轮前的高点和需要检查的异常样本，`context.json` 记录周边地物。`assets.json` 包含文件摘要、面数、遮罩原记录、标高与 glTF 校验结果。比较时原库的一个多分部对象可能对应多条记录。
- 三份 GLB 共 8 个可选节点、223,714 个三角面、8,861,404 字节。Khronos glTF Validator 报告 0 个错误、0 个警告。静态测试还逐 ID 校对 ZIP 中原值、节点覆盖面积、中心和最高顶点。
- 本地服务默认为 `http://127.0.0.1:18761/next/candidate.html`。预览脚本在测试进程内补齐缺少的地标注册。11 个日夜及街面视角均验证三组原始索引分别按 5、2、7 个 ID 隐藏，停用时全部恢复，再启用后重新隐藏。影像与 `viewer.json` 在 `checks/skyline/`。这是本机浏览器自动测试，未验证实体移动设备。
- 关闭三组覆盖即可显示原始库。原始 ZIP、人工校订和估高缓存均未改写。项目图片、原始公开网页和大规模影像均未另存。
