# 成都 Online

[浏览器直接玩](https://siyanhub.github.io/chengdu-online/) · [下载 Windows 试玩版](https://github.com/SiyanHub/chengdu-online/releases/latest) · [操作说明](demo/README.md) · [场景制作记录](research/) · [署名与许可](demo/ATTRIBUTION.md)

![锦里灯市，实际渲染截图](docs/jinli.jpg)

**按 P 选一条街落地，走进茶铺坐坐，或在路口叫车。** 这个项目用 Rust 和 Three.js 制作可以飞行、散步、驾驶的成都。建筑模型使用米制尺寸，近处可以看到屋面、街铺、护栏和树荫。

## 蓉城漫游

用网页打开[街区选择页](https://siyanhub.github.io/chengdu-online/)，或直接[在锦里选落点](https://siyanhub.github.io/chengdu-online/play.html?district=jinli&play=map)、[去草堂拾句](https://siyanhub.github.io/chengdu-online/play.html?district=caotang&play=poems)、[去博物馆拍翼龙](https://siyanhub.github.io/chengdu-online/play.html?district=nature&play=wings)、[到东站检票](https://siyanhub.github.io/chengdu-online/play.html?district=east&play=rail)。浏览器需支持 WebGL 2 和网页解压，模型按街区加载。

下载 Release 里的 `win-x64.zip`，完整解压后双击 **成都 Online.exe**。需要 Windows x64、WebView2 和 WebGL 2。程序只在本机启动服务，场景、字体、材质和光照均随包提供。

按 **B** 切换街区，从十张明信片选一处出发。你可以从洛带的客家民居上二楼，去森林花园中庭找茶台，穿过宽巷子的院门，在大慈寺与太古里间漫步，或在成都东站完成检票和登车。左下角的「地点集」有 65 个视角。

按 **N** 打开[街区地图](research/district_map.md)，点击路面选择步行或直接驾车。

新增的住宅街区可以走到[二十四城的 8 栋门厅](research/resblock.md)，也可以在[弗莱明戈的红瓦茶廊](research/resblock_flamenco.md)喝茶。

![十个街区选择页](docs/districts.jpg)

按 **M** 打开游记。先来一杯盖碗茶、投进三分球、在候车亭歇脚，天黑了再点亮一盏灯，或去桥边取景。驾驶有三条练习路线，顺着箭头到车位里停稳，就能记下成绩。

茶席喝完茶按 **T**，用三手牌练习听牌。选一张打出，看有哪些牌可以和，再比比哪种选择能和的张数最多。试试[听牌挑战](research/tea.md)和[东站乘车](research/station.md)。

「特别行程」里的 [**草堂拾句**](research/poems.md) 从正门走到茅屋书案。沿金色银杏叶走近标记，按 **F** 接诗，集齐八句，在纸上擦出一方朱印，保存自己的长卷。

![草堂拾句 · 手卷](checks/caotang/poems-city-pc-1440-scroll.jpg)

在游记里选 **观翼手记**，从[成都自然博物馆](research/nature.md)地形沙盘前出发。按 **F** 举起望远镜，右键转向或按方向键观察，滚轮调焦，瞄准翼龙身体后再按 **F**。照片可以收进手册并导出整页。

| 中庭 · 取景 | 六只翼龙 · 游戏内实拍 |
| --- | --- |
| ![望远镜实拍](checks/nature/wing-city-pc-1264-focus0.jpg) | ![六张观翼手记](checks/nature/wing-city-pc-1264-book.jpg) |

| 喝茶与听牌（市域版） | 驾车过路口 |
| --- | --- |
| ![大慈寺喝茶与听牌](checks/tea/city-1420-review0.jpg) | ![驾驶与导航箭头](docs/drive.jpg) |

| 场景 | 操作 |
| --- | --- |
| 自由飞行 | 按住右键看向，WASD 飞行，Q 下降，E 上升，Shift 加速，空格减速，右键加滚轮调速 |
| 选择街道 | 按 P 后点击地面，或按住 Shift 单击，G 切换步行 |
| 步行 | WASD 移动，靠近物件按 F，V 叫车 |
| 驾驶 | W 加速，S 刹车或倒车，A 和 D 转向，空格手刹，C 切换跟车、车头、高位和座舱视角，L 车灯，J 鸣笛，F 下车 |

从默认跟车视角连按三次 **C** 进入[驾驶座](research/drive_cabin.md)。按住右键可转头看街景。仪表会跟着车速和挡位变化，后视镜能看到后方车流。

![玉林东路驾驶座与路线，市域版](checks/drive/cab-route.jpg)

![安顺廊桥夜景，实际渲染截图](docs/anshun.jpg)

## 在本地从源码运行

仓库内已包含试玩所需的场景素材。安装 Node.js、npm 与 Python 3.10 或以上版本后，在项目根目录运行以下命令。

```powershell
npm ci
npm run demo
python dist/jinli/start.py
```

没有 WebAssembly 文件时会使用 JavaScript 兼容模式。动态车流需要 Rust 引擎。Windows 用户可以直接下载已包含引擎的免安装版，或使用 Rust 2024 edition 工具链和 MSVC 编译。

```powershell
cargo test --locked
rustup target add wasm32-unknown-unknown
./scripts/release_demo.ps1
```

脚本会生成 `dist/Chengdu-Online-Roam-*-win-x64.zip` 和 SHA-256 校验值。使用 Python 3.14 或以上版本打包可将十一个模型放入按需读取的压缩库。构建后可用 `python scripts/verify_arcade.py` 在新的目录中验证文件、压缩库和 Windows 启动。更完整的操作提示见[随包说明](demo/README.md)。

网页版可以独立构建。运行 `npm run pages` 并用本地 HTTP 服务打开，详情见[网页版构建与验证](research/web.md)。

## 市域工程与比例

试玩版将十一个精细模型放进十个独立场景，一次只载入当前街区。街区之间通过选择页切换。外围道路、相对位置与活动设计适合短程游玩，不能按现实路网导航。

本机全城版另有两段依赖全城路网的行程。按 **M** 选「的士接客」，从玉林东路连送四单，或选[「搭乘 1 路」](research/bus.md)，从武侯祠候车，乘车过桥到盐市口，途中可以下车步行。

完整市域工程的 Rust 核心、Windows 桌面端、WebAssembly 接口、渲染器和数据处理脚本也在仓库内。**市域地图、遥感底图与楼栋数据库单独存放**，全城模式需要匹配的 `city/` 数据。持有数据的开发者可以在根目录继续运行以下命令。

```powershell
Copy-Item target/wasm32-unknown-unknown/release/chengdu_model.wasm viewer/next/engine.wasm
npm run build
Copy-Item target/release/chengdu.exe '成都 Online.exe'
& './成都 Online.exe'
```

市域版可以按 **N** 直接在道路上选择起点或目的地，步行或驾车前往。按 **M** 选[玉林的士](research/cab.md)，可在玉林东路、玉林街、倪家桥路和一环路之间接送四位乘客。此任务需要本地全城路网。

参见[路线与操作](research/guide.md)、[住宅近景](research/dwellings.md)、[高层位置与修正](research/skyline.md)、[天祥广场和锦城一中](research/skyline_more.md)、[街巷访客](research/visitors.md)和[交通灯与转弯](research/intersections.md)。

模型以天府广场为原点，X 向东、Y 向上、Z 向南。每单位对应一米，地形块边长 4,096 米。建筑记录包含楼体分部，高度可能来自楼层换算或遥感估计。门窗、庭院、树木、车辆与人物含程序生成内容，不能据此判定真实门牌、居民、通行状况或工程尺寸。

部分建筑参考 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 提供的数据。模型及街区的修改方式、Poly Haven 材质和环境光来源详见[场景来源](demo/ATTRIBUTION.md)。第三方代码与字体许可见 [Three.js](viewer/THREE-LICENSE.txt)、[Lucide](viewer/LUCIDE-LICENSE.txt) 和 [字体目录](viewer/fonts)。