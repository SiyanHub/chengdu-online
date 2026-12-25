# 成都 SKP 与锦城广场东

[设计方 Sybarite](https://sybarite.com/projects/skp-chengdu/)与[景观设计 Field Operations](https://www.fieldoperations.net/project/skp-chengdu)公开了下沉商业空间和屋顶公园的关系。[设计介绍与航拍](https://www.gooood.cn/skp-chengdu-china-by-sybarite.htm)用于辨认南北两端、中轴、地下街、塔群和水池的形状。[立面和装置资料](https://m.thepaper.cn/newsDetail_forward_25667442)给出的 13 米用于控制 SKP-S 外立面的垂直尺度。地坪标高、楼层高差、中庭深度和墙面分格为模型推算值。图中可浏览室外露天部分与可见扶梯，未建立各店内部和地下停车场。

## 比例控制和假设

- 统一使用环球中心的局部坐标系，沿地块长边的正向与工程东轴逆时针夹角为 91.6°。在此基准上，公园地坪为 1.46 米，露天街中层为 −5.08 米，下层为 −11.54 米。公园底部在模型里留出真正的空间，桥下允许观察到较低楼层。地形网格上删除相应的盖面，外围道路继续服从城市地形。
- 以 [OSM 南端第一座塔](https://www.openstreetmap.org/way/1300804096)至 [第六座塔](https://www.openstreetmap.org/way/1300804101)的六条轮廓中心定位。根据两组公开高度、俯视投影及[南端现场图](https://www.jzda001.com/index/index/details?id=15068&type=1)，按图形对应的顺序取 26、39、39、39、26、26 米。每座塔的具体组别、半径、分节高度、落水范围和渐变灯光仍属推断。逐塔测试水落点与五处水池的关系，余量见[检查表](../checks/v2/skp.json)。
- [G 大道现场照片](https://cd.scol.com.cn/sdxw/202212/58781113.html)、[水幕与台阶侧视图](https://www.usgbc.org/projects/chengdu-skp)和[中庭内外环](https://www.openstreetmap.org/relation/19265481)用于判断玻璃盒、天井、水幕、廊桥、斜坡与深色平台的相对位置。中庭标注的檐口高度从下沉平台量起。装饰灯光和材质是计算着色。
- [北馆正射方向的航拍](https://www.sohu.com/a/677900141_332484)与[入口范围](https://www.openstreetmap.org/way/1242432484)用于判断中心方井、退台、铺装和浅庭。按该期影像把[水滴形地块](https://www.openstreetmap.org/way/1242432495)表现为草坪，季节与年份不同可能影响景观。入口标注的高度相对公园地坪计算。
- [面向环球中心的航拍](https://j.people.com.cn/n3/2022/1201/c94638-10178841.html)用于核对两侧关系。公园与地铁出入口根据道路与节点定位，具体棚体、绿篱、灯杆、通风井和树木外观为近似。134 条道路记录参与定位和校对，保留的商业街通道按不同楼层分别建模。施工期间残留的 64 条轮廓只在加载精细模型后隐藏，原始记录保留。工程未内嵌上述照片。

## 生成

在工程根目录使用项目 Python 依次运行 `scripts/skpbase.py`、`scripts/surface_model.py keys 0_-2`、`scripts/transport.py keys 0_-2`、`scripts/build_v2.py keys 0_-2`、`scripts/heightfield.py keys 0_-2`、`scripts/skp.py`、`scripts/addresses.py`。写出模型在 `city/v2/places/skp.glb`，树木与地面光斑随场地元数据加载。