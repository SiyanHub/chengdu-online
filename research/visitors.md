# 成都街巷与庭院里的访客

## 范围与依据

全城版与独立试玩版共用同一批人物、动作和局部路线。路径来源是各地标现有模型的街道中线、铺装边线、院落门洞和园路，再由模型三角面检测筛选。人物数量、身份、行进方向和时间由程序设定，不代表实地人流、营业情况或居民身份。仅在场景的公共步行空间活动，不涉及私人户内。底图和素材出处见[资料说明](../SOURCES.md)。

| 场景和建模记录 | 重点活动空间 | 行走段 | 驻足点 | 茶席预留 | 复查高度最大差 |
| --- | --- | ---: | ---: | ---: | ---: |
| [武侯祠与锦里](wuhou.md) | 前场、树荫、祠内院落、灯笼街摊位 | 36 | 34 | 3 | 16 mm |
| [宽窄巷子](kuanzhai.md) | 宽巷子、窄巷子、井巷子、部分门廊及院落 | 95 | 96 | 4 | 31 mm |
| [洛带](town.md) | 上下街、支巷与会馆前场 | 66 | 44 | 4 | 31 mm |
| [大慈寺与太古里](daci.md) | 寺前广场、院内、池边、商业步街与橱窗 | 98 | 47 | 4 | 30 mm |
| [七一城市森林花园](home.md) | 入口、公共园路、沿街及林下休憩处 | 31 | 21 | 4 | 15 mm |

326 段包含同一条街的平行动线和分段。242 个驻足点供镜头附近按需取用，摊主只出现在锦里、宽窄巷子和洛带。表中高度差为压缩后的路径和模型路面的采样误差，不能用于推断现实坐标精度或导航。

## 落地及避让

- [路线草图](../scripts/visitors-sites.mjs)采用各地标脚本原有米制坐标，指定行走段、拍摄方向、双人聊天朝向、摊主位置和驻足搜索半径。[离线检查](../scripts/visitors-routes.mjs)按地标逐一读取本机服务中的地表、原建筑遮罩、道路和精模。它先比对两个版本 GLB 的二进制几何和所有节点的平移关系，输出模型首个网格节点下的局部毫米偏移，试玩版不依赖全城锚点。锦里在试玩版中使用 `stage` 键。
- 每隔至多 17.7 厘米取样步行面。中心及左右前后须有地标铺装，邻点高差超过 4.1 厘米会断开路径。脚下不得进入机动车道及其边缘。额外排除茶椅、桌面、入座通道、种植树干和原建筑，碰撞求交与步行模式复用 `WalkGrid`、`hitPrism`。沿路检查脚底以上 9.6 厘米至 1.97 米的完整空间，覆盖邻接网格。
- 保留转角和高度变化，将位置取整到毫米。压缩后的动线路径再按最多 11.3 厘米间隔复查，半径 72.7 厘米。若占用冲突或高度偏差超过 32 毫米，在长段中间留空后分别重验，舍弃仍有疑问的段。驻足半径至少 67.4 厘米。包含两档网格和道具的人物动作采样，最大水平伸出约 64.5 厘米。
- 运行时检查可见模型的节点数和索引总量，结构不符时跳过。靠近玩家时，复查流入的路边设施、停放车辆和地面，动态车辆优先。考虑原有街头行人、其他访客和镜头的位置，减速、驻足、转身，近到可能遮挡时淡出。人物不写入玩家的碰撞网格，不占用茶席，也不会改变玩家的落脚点。检查属于离散采样，不能排除所有手部、衣角或高速移动时的短时交叠。几何内容变化但索引总量不变时仍须重新生成路线。

## 人物与绘制

[访客控制](../viewer/next/visitors.mjs)复用街头行人的步态、脚底贴合、灯光、接触阴影和骨骼批量绘制。步态相位随实际位移推进。摄影客双手举机、逛街客滑手机、店员托盘招呼、纳凉客摇折扇、采购客挎纸袋、聊天客点头摆手。双臂求解保持上臂和前臂长度，双手可以对准同一件道具。衣服、脸型和配饰在[人物造型](../viewer/next/visitorsWardrobe.mjs)定义，[姿态](../viewer/next/visitorsPose.mjs)控制视线、停顿和手势。均为程序生成，沿用街头行人的独立服色。

`createVisitors(host)` 返回对象的 `enabled` 跟随行人选项，`update(dt)` 接收秒，`moving` 表示当前有可见访客，`stats` 提供调试计数，`dispose()` 释放绘制资源。摄影取景、摄影任务、驾驶挑战和轨道模式可由主控隐藏。行人关闭时清空实例和地标引用。

- 常规上限 27 人，半径 82 米，近景切换中心 16 米。启动时宽度小于 760 像素或浏览器报告设备内存不超过 4 GB 时，上限 14 人，半径 59 米，近景切换中心 10.7 米。两档切换各留 1.8 米缓冲。
- 近距俯瞰增加 9 米选取半径，超过局部地面 66 米后淡出。候选优先考虑镜头前方、距离和上一轮可见性。转头后先退出远处人选，再给新近景让位，避免超过预算。
- 近景单人网格最多 4,244 个三角形，远景最多 1,160 个。六种造型各两档实例，接触阴影一批。绘制统计只计算访客主场景提交，不包括其他人物、建筑、单独的投影通道或后处理，不能用作整帧性能结论。

## 可复核测试

在项目根目录运行。路线脚本需要本地全城服务 18763 和 `demo/art/*.glb.br`。默认只校验，模型更新后再加 `--write` 生成 [visitorsPaths.mjs](../viewer/next/visitorsPaths.mjs)。

```powershell
node --max-old-space-size=512 scripts/visitors-routes.mjs
node --disable-warning=MODULE_TYPELESS_PACKAGE_JSON scripts/visitors-check.mjs
node scripts/visitors-views.mjs jinli stall court market kuan town shops temple mall shopfront home green
.venv/Scripts/python.exe scripts/check_demo.py visitors-views.mjs jinli kuan town temple mall home
```

[骨架与模拟测试](../scripts/visitors-check.mjs)覆盖六种角色共 3,600 帧，按每五帧一次复核两档模型各顶点的姿态范围。另以五区两档共 8,400 帧模拟驻足与转身，透明度超过 0.92 的访客中心最小间距约 1.18 米。附加测试验证新障碍出现和移除、模型结构不符、开关、54 米俯瞰、182 米远距隐藏与资源释放。

[浏览器脚本](../scripts/visitors-views.mjs)默认在内存里编译当前源码，使用实际本地服务加载场景。全城 12 机位和试玩版 6 机位在 1336 × 780 视口下检查通过，落脚纠偏均为零，访客单帧抽样最高 12 批、42,197 个三角形。最后一站通过真实行人复选框和取景样式切换检查隐藏与恢复。设置 `SOURCE=0` 可直接测已打包的 app.js，设置 `SNAP=0` 可关闭截图。窄屏是桌面浏览器的视口模拟，未测实体手机。

以下命令在独立试玩包自带的本地服务上验证了夜景六个机位。访客上限 14 人，六次抽样最高 9 批、21,028 个三角形。没有浏览器脚本错误或落脚纠偏。

```powershell
$env:SOURCE=0
$env:W=396
$env:H=844
$env:AA=1
$env:HH='night'
$env:WAIT=2460
$env:RUN='portable'
.venv/Scripts/python.exe scripts/check_demo.py visitors-views.mjs jinli kuan town temple mall home
```

## 实际游戏画面

| [锦里](../checks/visitors/final-jinli.jpg) | [宽巷子](../checks/visitors/final-kuan.jpg) |
| --- | --- |
| ![街上端着茶盘的访客](../checks/visitors/final-jinli.jpg) | ![宽巷子步行](../checks/visitors/final-kuan.jpg) |
| [洛带古镇](../checks/visitors/final-town.jpg) | [森林花园](../checks/visitors/final-home.jpg) |
| [太古里](../checks/visitors/final-shopfront.jpg) | [武侯祠](../checks/visitors/final-court.jpg) |

[竖屏夜游 · 独立试玩包](../checks/visitors/portable-jinli.jpg)
