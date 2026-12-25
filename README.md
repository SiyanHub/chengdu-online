# 成都 Online

**一座可以从高空飞到街边、坐下喝茶、上车兜风的成都。**

这个项目用米制坐标组织建筑、街巷、绿地、桥梁和地形。把镜头拉到屋顶上方可以检查楼体，点选路口可以走到街上。街边车辆能驾驶，路灯、茶座与篮球架有各自的交互。项目持续开发中。

## 工程与数据

这个仓库跟踪 Rust 核心、Windows 桌面端、WebAssembly 接口、Three.js 场景与数据处理代码。完整市域数据在本地独立存放。克隆仓库可以编译、运行 Rust 单元测试。全城模式还需要对应版本的 `city/` 数据包。

模型以天府广场为原点，X 向东、Y 向上、Z 向南。每单位对应一米，地形块边长 4,096 米。市域使用多期地理资料及遥感估计。建筑记录包含楼体分部，高度可能来自层数换算或模型推断。立面、庭院、树木、行人设施与车辆含程序生成内容，无法据此判定真实门牌、住户、通行状况或工程尺寸。

## 操作

| 场景 | 操作 |
| --- | --- |
| 空中 | 按住右键看向，WASD 飞行，Q 下降，E 上升，Shift 加速，空格减速 |
| 选街道 | 按 P 后点击地面，或按住 Shift 单击，G 退出 |
| 步行 | WASD 移动，靠近物件按 F，V 调车 |
| 驾驶 | W 加速，S 刹车及倒车，A 和 D 转向，空格手刹，C 切换镜头，L 车灯，J 鸣笛，F 下车 |

## 构建

需要 Rust 2024 edition 工具链、Node.js 与 npm。桌面端使用 Windows MSVC 工具链和 WebView2。以下为 PowerShell 命令。

```powershell
cargo test --locked
rustup target add wasm32-unknown-unknown
cargo build --locked --release --target wasm32-unknown-unknown --lib
Copy-Item target/wasm32-unknown-unknown/release/chengdu_model.wasm viewer/next/engine.wasm
npm ci
npm run build
cargo build --locked --release --features desktop
```

在具有匹配数据包的项目根目录，运行 `target/release/chengdu.exe` 进入桌面模式，或运行 `target/release/chengdu.exe --open` 通过浏览器进入。服务只监听本机回环地址。

## 署名

市域制作使用 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的数据及多套公开地理数据。地理数据适用各自授权。第三方代码与字体的许可见 [Three.js](viewer/THREE-LICENSE.txt)、[Lucide](viewer/LUCIDE-LICENSE.txt) 和 [字体目录](viewer/fonts)。
