# 草堂拾句

[直接进入游戏](https://siyanhub.github.io/chengdu-online/play.html?district=caotang&play=poems) · [杜甫草堂模型、诗句与版本](caotang.md)

在「游记」的「特别行程」选草堂拾句。正门前有一条散落金叶的小径。推摇杆或按 WASD 往里走，到题签前按 F。读上句，从三张笺里选出原诗下句，选错了可以再读一遍。也可以按 1、2、3，或用方向键与回车。接对后会翻出原题，按 F 合上。用 Esc 合上未答的诗笺不会记为答对。

| 杜甫草堂 · 正门 | 茅屋 · 书案 |
| --- | --- |
| ![沿金叶前行](../checks/caotang/poems-city-pc-1440-entry.jpg) | ![书案拓印](../checks/caotang/poems-city-pc-1440-ink.jpg) |

沿石桥、诗史堂、柴门、工部祠、少陵草堂碑亭、四松走到茅屋书案。诗笺也能在自由步行时拾取，不必按次序。若在别处拾齐，回到书案按 F 拓印。用鼠标或手指擦过朱印，或分三次按下拓印按钮。合卷后点画面或「放大」，从右向左拖动阅读，保存为 2048 × 1320 的 JPG。

![八笺合卷](../checks/caotang/poems-city-pc-1440-scroll.jpg)

按 M 可以从任何街区进入这段行程。八句的收集进度保存在当前浏览器、地址与端口下。合卷后可以在正门和书案翻看或选择「再走一遍」。复习途中刷新会回到已完成的长卷。浏览器禁止本地存储时，请在离开页面前先保存成图。

| 触屏答诗 | 小屏游记与特别行程 |
| --- | --- |
| ![触屏接诗](../checks/caotang/poems-city-touch-390-question.jpg) | ![特别行程](../checks/caotang/menu-city-extras.jpg) |

## 运行方式

- [路线与笔触](../src/poetry.rs)由 Rust 编译到 WebAssembly。就近投影使用东、北、高三个分量，以较大的竖直权重避开阶下的相邻路段。金叶围绕实际投影点排列。每处站点有独立的位置、高度、视角和杜诗原句。
- 同一批路径在全城模型与独立街区里分别保存，坐标系不同。八段折线在平面投影上合计约 245.77 米，沿三维折线约 246.17 米。角色行走在节点容差内就转向，所以游戏计程约 245 米。
- 拓印把笔触当成线段扫过纸面。每行用 24 位掩码保存已着色的格子，来回擦同一处不会增加覆盖率。程序将印章、游戏中拍摄的茅屋与八首诗排成一张长卷。
- 题目、摆放位置和任务顺序属于游戏设计。诗句采用杜甫古诗，取自[模型记录中的古籍出处](caotang.md#八站诗句)。没有采用现代译文。

## 复测

```powershell
cargo test --locked
node scripts/poem-math.mjs
$env:VIEWER = 'http://127.0.0.1:18763/'
node scripts/poem-walk.mjs
node scripts/journal-layout.mjs
$env:ARCADE = '1'
$env:MOBILE = '1'
python scripts/check_demo.py poem-walk.mjs
python scripts/check_demo.py journal-layout.mjs
```

- [几何校验](../scripts/poem-math.mjs)对每个场景检查 4,640 次路径投影、八处答案的三种槽位和断开的路线。存在 Rust 核心时，还会对照脚本实现随机验证 10,000 组投影与笔触。
- [行走校验](../scripts/poem-walk.mjs)调用角色的实际碰撞解算沿路移动，用浏览器输入完成交互、错答、退出重开、拓印、手卷放大及 JPG 下载。完整测试还会重新载入，在正门翻看、重走，并核对原有合卷记录。
- [游记面板](../scripts/journal-layout.mjs)从 340 × 594 到 1440 × 900 检查十二种尺寸，验证滚动后的关闭键、驾车路线选择和草堂入口。触屏结果来自浏览器模拟，尚未在实体手机上确认。
