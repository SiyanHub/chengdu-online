# 成都 Online

[下载 Windows 试玩版](https://github.com/SiyanHub/chengdu-online/releases/latest) · [操作说明](demo/README.md) · [场景制作记录](research/) · [署名与许可](demo/ATTRIBUTION.md)

![锦里灯市，实际渲染截图](docs/jinli.jpg)

**按 P 选一条街落地，走进茶铺坐坐，或在路口叫车。** 这个项目用 Rust 和 Three.js 制作可以飞行、散步、驾驶的成都。建筑模型使用米制尺寸，近处可以看到屋面、街铺、护栏和树荫。

## 灯下锦里

下载 Release 里的 `win-x64.zip`，完整解压后双击 **成都 Online.exe**。需要 Windows x64、WebView2 和 WebGL 2。程序只在本机启动服务，场景、字体、材质和光照均随包提供。

按 **M** 打开游记，从六张卡片任选一张出发。先来一杯盖碗茶、投进三分球、在候车亭歇脚，天黑了再点亮一盏灯，或去桥边取景。驾驶有三条练习路线，顺着箭头到车位里停稳，就能记下成绩。

| 选一处出发 | 驾车过路口 |
| --- | --- |
| ![游记与六枚印章](docs/journal.jpg) | ![驾驶与导航箭头](docs/drive.jpg) |

| 场景 | 操作 |
| --- | --- |
| 自由飞行 | 按住右键看向，WASD 飞行，Q 下降，E 上升，Shift 加速，空格减速，右键加滚轮调速 |
| 选择街道 | 按 P 后点击地面，或按住 Shift 单击，G 切换步行 |
| 步行 | WASD 移动，靠近物件按 F，V 叫车 |
| 驾驶 | W 加速，S 刹车或倒车，A 和 D 转向，空格手刹，C 切换镜头，L 车灯，J 鸣笛，F 下车 |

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

脚本会生成 `dist/Chengdu-Online-Jinli-*-win-x64.zip` 和 SHA-256 校验值。更完整的操作提示见[随包说明](demo/README.md)。

## 市域工程与比例

试玩场景沿用锦里、武侯祠和安顺廊桥的模型，将其组合到一个独立游戏街区中。道路、相对位置与活动设计适合短程游玩，不能按现实路网导航。

完整市域工程的 Rust 核心、Windows 桌面端、WebAssembly 接口、渲染器和数据处理脚本也在仓库内。**市域地图、遥感底图与楼栋数据库单独存放**，全城模式需要匹配的 `city/` 数据。持有数据的开发者可以在根目录继续运行以下命令。

```powershell
Copy-Item target/wasm32-unknown-unknown/release/chengdu_model.wasm viewer/next/engine.wasm
npm run build
Copy-Item target/release/chengdu.exe '成都 Online.exe'
& './成都 Online.exe'
```

模型以天府广场为原点，X 向东、Y 向上、Z 向南。每单位对应一米，地形块边长 4,096 米。建筑记录包含楼体分部，高度可能来自楼层换算或遥感估计。门窗、庭院、树木、车辆与人物含程序生成内容，不能据此判定真实门牌、居民、通行状况或工程尺寸。

部分建筑参考 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 提供的数据。模型及街区的修改方式、Poly Haven 材质和环境光来源详见[场景来源](demo/ATTRIBUTION.md)。第三方代码与字体许可见 [Three.js](viewer/THREE-LICENSE.txt)、[Lucide](viewer/LUCIDE-LICENSE.txt) 和 [字体目录](viewer/fonts)。