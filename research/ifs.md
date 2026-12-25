# 成都 IFS 的建模依据

## 各楼高度

场地和四塔的定位来自 OSM 建筑 w430060724 和 w653498822 至 w653498825。采用 CTBUH 的[项目资料](https://www.skyscrapercenter.com/complex/876)及[一号楼资料](https://www.skyscrapercenter.com/building/chengdu-international-finance-square-tower-1/9252)。一、二号塔各取 247 米、50 层，三号楼取 188 米、48 层，四号楼取 198 米、46 层。地图中一、二号塔的 248 米、48 层标签保留在原始记录。部分资料的总高和层数口径不同。

参考[建筑设计方 Benoy](https://www.benoy.com/projects/chengdu-ifs)、[国金豪庭](https://www.ifsresidences.com/zh-cn/Pages/about-us)、[开业资料](https://www.prnasia.com/story/91986-1.shtml)、[攀墙熊猫介绍](https://www.ifsresidences.com/en-us/attractions/detail/4)和[红星路临街视角](https://www.hkcd.com.hk/content_p/2024-07/01/content_173280.html)还原商业裙楼。由约 15 米高的《I Am Here》雕塑与楼层关系估算商场屋顶为 38.86 米，花园铺面高约 39.2 米。基准为局部地形。攀墙的躯干、四肢、头、耳、鼻和眼部以几何曲面简化成折面，黑白分界线贴合实际三角面。商铺名称按不同时期可见的招牌作辨识用，不能当作现时店铺清单。

## 七楼花园怎样定位

图像仅用于人工观察、拾取像素位置和建模，模型中未嵌入照片。三幅画面按拟合顺序列出。

|参考|比对画布|外凸店面屋面角点偏差中位数|最大偏差|
|--|--:|--:|--:|
|[Wade and Leta，俯拍](https://wadeandleta.com/works/stop-listen-look)|1080 × 720|3.92 px|9.23 px|
|[锦江区楼宇介绍，斜俯拍](https://www.sohu.com/a/444082170_100027972)|1000 × 610|4.17 px|7.60 px|
|[四川在线，夜景](https://sichuan.scol.com.cn/ggxw/202108/58244395.html)|1024 × 682|6.55 px|13.21 px|

[相机拟合程序](../scripts/ifs_bundle.py)依据四个玻璃盒屋面角点、多处同名地物和裙楼先验，联合求解三台近似针孔相机及局部体量。首轮拟合约束见 [ifs_reference.py](../scripts/ifs_reference.py)。以熊猫处为局部原点，沿临街面取横轴，玻璃盒、雨棚和花园按照片回投调整。转角处的 IFS 玻璃外挑体单独旋转约 19.36°，其余三处的宽度、高度和进深均独立。七处草坡、内圈步道、长廊、白色铺装、上层露台与酒店依次接合。

表格来自对 [最终模型](../city/v2/places/ifsmall.glb) 的[几何回读](../scripts/ifs_check.py)。每张图比较 16 个角点，见[误差记录](../checks/v2/ifs.json)。这些点同时参加过拟合，相机内外参数及部分遮挡点都靠估计，误差按原图像素统计。**不能把这些数值换算成绝对定位精度，也不能推及其他建筑。** 预览中的视角为普通透视，无照片中的裁切、横滚和主点偏移。查看[斜俯视](../checks/v2/match2_alt0.jpg)、[夜景](../checks/v2/match2_alt2.jpg)、[熊猫近景](../checks/v2/match2_panda.jpg)。

## 可见细节和局限

- 主要道路侧入口、外挑体与外墙、电扶梯、玻璃门、外摆和长廊可近看。两部静态扶梯根据坡度和落差细分为 54 级，程序验证从街边沿左侧走到上层门厅并原路返回。真实阶数、板块分缝、扶手材料、灯光为估算，商场内部未建模。
- 园路、草坪轮廓根据上述画面推断。个别草坡和树冠高度、装置造型、椅子分布、屋面设备、灯带等为示意。照片跨越不同年份和临时布展期，模型未添加短期展览。
- 原始分割中临街的七条候选记录视作立面构件或广场误识别，主模型合并，原始文件保留。建筑信息按裙楼与各塔分别提供。
- 生成入口为 [ifs_towers.py](../scripts/ifs_towers.py) 与 [ifs_mall.py](../scripts/ifs_mall.py)。另见 [ifs_front.py](../scripts/ifs_front.py)、[ifs_green.py](../scripts/ifs_green.py)、[ifs_walk.py](../scripts/ifs_walk.py) 及 [roof_bear.py](../scripts/roof_bear.py)。
