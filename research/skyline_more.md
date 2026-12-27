# 天祥广场双塔与锦城一中校舍

这两处承接[全城高层筛查](skyline.md)，单独生成。模型以米为单位，沿用现有城市库的轮廓和投影。天祥双塔有项目高度，校舍仅有照片和设计图提供尺度依据。两处都没有现场测绘。

| 地点 | 全景 | 局部 |
| --- | --- | --- |
| 东方希望天祥广场 | ![两座折角办公塔楼](../checks/skyline_more/tianxiang.jpg) | ![西侧入口夜景](../checks/skyline_more/tianxiang-west-night.jpg) |
| 金苹果锦城一中 | ![校界内部体量关系](../checks/skyline_more/jinchengyi.jpg) | ![公寓窗带与餐厅屋面](../checks/skyline_more/jinchengyi-dining.jpg) |

## 东方希望天祥广场

两座楼都在[同名商业地块](https://www.openstreetmap.org/way/1307164284)内。两栋高楼的折角相向，西侧临吉庆五路，东侧临天府大道。原库两项高度均为 219 米，沿用这一取值。[Doka 项目技术资料](https://www.doka.com/cn/references/Tianxiang_square)给出了塔楼层高、总高、层数和近似周长。[CTBUH 项目组](https://www.skyscrapercenter.com/complex/1048)及其[年度报告第 7 页](https://www.skyscrapercenter.com/research/CTBUH_ResearchReport_2016YearInReview_Chinese.pdf#page=7)可交叉核对总高和层数。

| 轮廓 | 项目周长参考 | 投影轮廓周长 | 模型高度 | 公开层数 |
| --- | ---: | ---: | ---: | ---: |
| [西南塔 w544847786](https://www.openstreetmap.org/way/544847786) | 约 191.55 米 | 191.77 米 | 219 米 | 45 |
| [东北塔 w657848082](https://www.openstreetmap.org/way/657848082) | 约 191.55 米 | 192.44 米 | 219 米 | 45 |

两栋楼共用双塔中点的地形标高。地图投影周长与技术资料的差距都小于 1 米，只用于核对对象。社区资料的 `source:height` 同为 skyscrapercity.com，两个标签可能依赖同一来源。

- 标准办公层按 3.9 米，第 39 到 44 层各 6.35 米，第 45 层 6.3 米。楼板节奏按这一描述生成。
- 为容纳入口和高差，首层取 8.6 米，第二至四层各 5.2 米。第 15、31 层各留 6.5 米模拟设备带。由此得到的模型屋面为 206.4 米，上部留 12.6 米楼冠。这六层的尺寸、设备带位置与楼冠关系均为建模假设。
- 玻璃幕墙、金属竖线、低区石材、门前铺装和宽雨篷参考[项目管理方的介绍](https://www.wacs.cn/index.php?a=show&c=index&catid=20&id=333&m=content)与[楼宇信息平台的外景及入口图](https://www.shjqcz.cn/)。现有商业裙房及住宅未替换，入口朝向、字号、构件分格与灯光只作近景示意。东西两个入口的铺装与资料内相邻轮廓无交叠，离最近道路估计边线分别有约 28.4 米、4.3 米。台阶随地面遮挡逐级收边，原始行走地形和碰撞不变。

[夜景](../checks/skyline_more/tianxiang-night.jpg) · [高区与楼冠](../checks/skyline_more/tianxiang-roof.jpg) · [东门](../checks/skyline_more/tianxiang-gate.jpg)

## 金苹果锦城第一中学

学校的[公开介绍](https://intl.jpgzx.com/environment.aspx?t=9)与[建筑师图文](https://www.sohu.com/a/393267096_120051834)给出南北区布局和花瓣形学生餐厅。建筑师图文的总图、教学空间示意、餐厅轴测图及公寓群实景是本轮主要外观依据。图中可辨的屋面与窗带足以判断这里原有的百米级塔楼不符合照片，但不能从中读出逐栋精确标高。

[学校用地 w946734508](https://www.openstreetmap.org/way/946734508)完全包含以下 7 个轮廓。其余楼体、校外公寓和围墙没有做批量调整。原数据中这些轮廓都没有明确楼层标注。按原高度与占地面积相乘，七个体块的包络体积合计约 84.46 万立方米。即使假设均为 4.5 米层高的实心等截面楼，折算楼面仍约 18.77 万平方米。校方及设计介绍正文给出的南北区总建筑面积约 9.44 万平方米，设计介绍末尾另列约 9.62 万平方米。该算法只帮助发现整组尺度异常，不能用来反算每栋楼高，尤其不能直接套用在架空层、挑空中庭或地下空间上。

| 轮廓 | 原来源 | 原高（米） | 新模型最高点约（米） | 主要判断 |
| --- | --- | ---: | ---: | --- |
| [w729995059](https://www.openstreetmap.org/way/729995059) | match | 103.66 | 25.1 | 公寓群南折翼，约七排窗带 |
| [w729995060](https://www.openstreetmap.org/way/729995060) | match | 151.54 | 25.1 | 公寓群北折翼，约七排窗带 |
| [w729995063](https://www.openstreetmap.org/way/729995063) | match | 126.86 | 21.9 | 北侧短翼，按六排窗带推算 |
| [w729995061](https://www.openstreetmap.org/way/729995061) | blend | 59.43 | 13.1 | 多瓣形轮廓，含屋面采光棚 |
| `c3509372` | cb | 106.41 | 21.2 | 西侧教学翼，按五层体量推算 |
| `c3509295` | cb | 133.15 | 24.9 | 南区北翼，按六层体量推算 |
| `c670141` | cb | 58.36 | 24.9 | 南区南翼，按六层体量推算 |

餐厅是最有把握的定位依据。设计图将六个就餐区布置在中部周围，建筑平面与唯一的多瓣形轮廓相合。活动屋面高取 10.08 米，采光棚顶取 13.12 米，屋顶画四组球场线。庭院露天剧场只用扇形地面铺装表示，未下挖地形。绿化避让以原树木数据为准。

公寓按照片中的青白窗套、栏杆和局部百叶表现，竖向节距假设为 3.24 米。三个 `cb` 轮廓来自本地遥感底图。它们位于教学区，按校园公开图中的教学楼外观和常见开间推算，竖向节距取 3.75 米。两类楼的屋顶均假设局部凸起约 2.43 米。这些翼楼缺少独立的楼号和竣工高度，逐栋用途、层数及门窗排列仍有误差。模型保留 `floors=0`，另以 `estimatedBands` 记录用于画窗带的数量。现有数据缺失的中庭、通廊、运动场和地下设施未补齐。不提供校园内部通行指引。

[餐厅夜景](../checks/skyline_more/jinchengyi-dining-night.jpg) · [南区](../checks/skyline_more/jinchengyi-study.jpg) · [西侧教学翼](../checks/skyline_more/jinchengyi-west.jpg)

## 重建与验收

在工程根目录使用项目既有 Python 环境、字体、Node 依赖和本地全城库。公开仓库不附带底图、地理快照和本机运行日志。最近的预览使用本地服务 `http://127.0.0.1:18761/next/candidate.html`。

```powershell
.venv/Scripts/python.exe -B scripts/skyline_more_tx.py
.venv/Scripts/python.exe -B scripts/skyline_more_school.py
.venv/Scripts/python.exe -B scripts/skyline_more_audit.py
.venv/Scripts/python.exe -B scripts/skyline_more_preview.py
```

- 本地 `checks/skyline_more/source.json` 保留局部投影轮廓、地形、道路及地块。与第一批共用 `skyline_base.py`、`skyline_preview.py` 和 `skyline_audit.py`。如需从原始缓存重新提取，可另行运行 `scripts/skyline_more_source.py`。常规重建不需要重新提取、下载影像或改动城市库。地图数据 © OpenStreetMap contributors。数据产品见[项目来源](../SOURCES.md)。
- 本地 `checks/skyline_more/assets.json` 逐项留有原来源、ID、占地、旧高、新高、SHA-256 和 glTF 校验结果。两份 GLB 共有 9 个可选节点，126,964 个三角面，5,725,132 字节。Khronos 校验器报告 0 个错误、0 个警告。
- 静态测试将每条被遮盖记录与 `solid.zip` 中的原始记录对照，核对标高、投影中心、占地、外部重复遮罩、校界归属、运动场线及天窗相互避让。庭院树木位置另与 `wood.zip` 核对。
- 本地 `checks/skyline_more/viewer.json` 记录本机浏览器十个视角的昼夜、机位与运行状态。默认测试在进程内编译当前查看器，在缺少注册项时临时补齐。双塔和学校各五个视角，先确认对应的 2、7 个底图对象已隐藏，再暂时关闭相应组，确认恢复到 0 个隐藏，重新启用后遮罩数还原。没有验证实体移动设备或完整发行包。
- 两份 GLB 均使用节点 `extras.replaces`。停用相应覆盖组即可回到原模型，原始城市 ZIP 和人工校订均未修改。查看器注册参数为 `['tianxiang',197,-11654,2840]` 与 `['jinchengyi',1094,-15247,1860]`。
