# 成都三维模型 | 资料、署名和误差

工程始于 2026 年 12 月。整理、裁切、配准、重投影、网格和纹理生成均在本机完成。数据跨越多个年份，模型没有统一的现状日期。市域范围按地图边界确定，面积和数量来自本机处理结果。

## 模型涵盖什么

采用 OpenStreetMap 成都市关系 2110264 及所属 20 个区市县。市界在本地平面上的面积为 14,333.50 平方公里。20 个子区合并后与市界的对称差面积为 0。可对照成都市档案馆的行政范围介绍。 [市界](https://www.openstreetmap.org/relation/2110264) · [成都市档案馆](https://www.saac.gov.cn/daj/szdagjsdxal/202504/581434c8df664a3b8cf1df50020052c3.shtml)

### 当前本地全城版

`city/v2/summary.json` 记录 918 个建筑分块、1,913,575 条记录和 36,351,640 个三角面。住宅类候选 1,696,918 条，包含 41,711 条直接标注。记录含分部和跨块条目，不等于楼栋数或家庭数。数据取自多个年份，地标覆盖层还会替换一部分通用外壳。独立试玩版的范围与署名见 [demo/ATTRIBUTION.md](demo/ATTRIBUTION.md)。

- 每个场景单位按一米处理。轮廓、高度和用途分开记来源。缺少标高的房屋会参考楼层、邻近同类建筑、遥感估高和公开项目资料。建筑和街景精度因地而异。不能直接推断真实尺寸、户型、住户信息或现场通行条件。
- [住宅估高](research/towers.md) 包含 2,082 条调整，仍属估算。[疑似重复轮廓](research/seams.md) 中有 162 条移到可恢复的复核层。[住宅类型](research/houses.md)、[门前空间](research/fronts.md) 和 [街面近景](research/dwellings.md) 说明了门窗、外机、栏杆等细节的布置逻辑。
- 重点位置另建可交互几何，见 [大慈寺与太古里](research/daci.md)、[武侯祠与锦里](research/wuhou.md)、[成都东站](research/east.md)、[七一城市森林花园](research/home.md)、[宽窄巷子](research/kuanzhai.md) 及 [洛带古镇](research/town.md)。每篇列出建筑依据、推演部分和检查方法。道路及立交请参见 [驾驶寻路](research/routes.md)。
- 全城库、复核所需的中间地理数据与可重新下载的原始文件不随 GitHub 公开包提供。文中 `city/`、`raw/`、`cache/` 和部分 `checks/` 为本地制作时的路径。下方“早期合并统计”只用于复核最初的处理过程。

## 资料和使用方式

1. © OpenStreetMap contributors。四川提取包由 Geofabrik 提供，PBF 内时间戳为 2026-12-23T21:21:27Z。使用边界、楼房、分部、层数、桥梁、路网、河湖、绿地、地名和其他地物。保留 w 前缀的 way 编号和 r 前缀的 relation 编号。原始 PBF 的 MD5 为 e40e1b0d02ad5ce4f133a937d4f664c5。OSM 数据与其衍生数据库适用 ODbL 1.0。 [四川数据](https://download.geofabrik.de/asia/china/sichuan/) · [署名与版权](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)

2. Zheng, Yue 等，CBMF v2，2026-02-12，四川 Sichuan.gdb，CC BY 4.0。提取建筑多边形、ID、height 与 class_pred。编号用 c 加原始 ID 表示。用途来自分类模型，住宅分类可能把其他建筑包括进来。高度字段来自 Che 等的 3D-GloBFP。发布年份与上游遥感观测年份有差别。 [CBMF](https://zenodo.org/records/18595960) · [3D-GloBFP 数据](https://doi.org/10.5281/zenodo.11397014) · [方法论文](https://essd.copernicus.org/articles/16/5357/2024/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

3. Wanben Wu，CNBH-10 m，2020 年建筑高度模型。使用 X103Y31 和 X105Y31 两幅栅格补充缺失高度。在轮廓内取代表点及其附近有效像素，优先采用中位数。单个像素可能覆盖多栋房屋。 [CNBH-10 m](https://zenodo.org/records/7923866) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

4. Copernicus DEM GLO-30，使用 N30E102、N30E103、N30E104、N31E103、N31E104 五个图幅。它记录地表高度，包含部分树木和房屋。对建成区做低包络与平滑处理，在 32 米网格上近似地形，山区保留更多起伏。地形并非实测裸地。 [数据目录](https://registry.opendata.aws/copernicus-dem/) · [Copernicus 产品说明与许可](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)

   地形衍生品署名

   Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.

5. Zanaga 等，ESA WorldCover 2021 v200，10 米土地覆盖和 Sentinel-2 RGBNIR 年度合成影像。© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021)。在本地平面重采样到 8 米以匹配分块，原始细节仍受 10 米分辨率限制。卫星图经过显示曲线调整，缺值区使用土地覆盖配色。 [WorldCover 与合成影像](https://esa-worldcover.org/en/data-access) · [WorldCover 数据](https://doi.org/10.5281/zenodo.7254221) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

6. Yecheng Zhang 等，[CMAB v7](https://doi.org/10.6084/m9.figshare.27992417.v7)，匹配到现有轮廓，辅助判断建筑年代、用途和高度。Yongyong Fu 等，[CHRUC](https://doi.org/10.6084/m9.figshare.35011330.v1)，采用 2024 年成都分类结果。Zhuohong Li 等，[SinoLC-1](https://doi.org/10.5281/zenodo.8103779) 用于地表分类对照。三者均按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 署名。重投影、采样和类别合并后仍存在位置和分类误差。

7. [Meta 与世界资源研究所 WRI，2026，CHMv2](https://github.com/awslabs/open-data-registry/blob/main/datasets/dataforgood-fb-forestsv2.yaml)。Source imagery for CHM © 2016 [Vantor](https://vantor.com/product/vivid/mosaic/)。树冠高度预测用于估计树丛分布、遮挡和邻域环境。树干位置和树种为程序推断。

交互程序使用 three.js，许可保存在 viewer/THREE-LICENSE.txt。原始文件清单见 raw/sources.jsonl，PBF 下载回执见 raw/osm.headers，卫星图像范围见 raw/s2_ranges.json。成果在本机浏览。对外使用前请保留相关署名，并核对各原始数据的授权、数据库共享条件及使用场景。

## 早期合并统计

第一版合并后为 1,928,701 条轮廓及分部。下表是当时的高度来源，后续会因分割、匹配、剔除与资料复核而改变。

先核对 OSM 主体、裙楼、屋顶与其他分部。以分部内点所属的最小外轮廓建立关联。分部覆盖了主体大部分时，保留分部，去掉重复整体。其余主体会扣除相交区域。532 条施工记录单独放在 city/construction.geojson，不按规划楼高当作完成建筑。资料缺少外环等问题记录在 cache/osm.json。

从 CBMF 取得 1,967,039 条市界内的候选轮廓。对面积相近且空间对应的轮廓，分组估计偏移并用另一组验证。只有 10 个分块达到平移条件，其他分块保持原坐标。具体判据及位移见 scripts/merge.py 和 checks/merge.json。剔除 124,915 条重叠候选、1,194 条明显落水候选、5,744 条落在等级道路内部的候选。少量相交处做差集。保留 1,835,186 条，与 93,515 条 OSM 建筑及分部合并。不同年份、遮挡和分割差异仍可能导致错位、漏检、重复和穿插。

| height_src | 条数 | 建模采用的楼高 |
| --- | ---: | --- |
| doc | 7 | 已查资料的重点地标 |
| osm | 4,520 | 地图标注高度，未逐栋实测 |
| tag | 405 | 地图注明为估算 |
| floor | 8,859 | 标注层数乘参考层高并计入已标屋顶 |
| cb | 1,835,186 | CBMF 轮廓自带的遥感估高 |
| match | 38,555 | 给对应 OSM 轮廓转用的 CBMF 高度 |
| grid | 29,262 | CNBH 栅格估高 |
| roof | 5 | 依据父轮廓或分部形态推算 |
| rule | 11,902 | 资料不足，按类型或面积推算 |

遥感类合计 1,903,003 条，占 98.67%。同一建筑有地图明确标高或核对过的资料时优先保留这些值。按标注层数换算时，一般住宅采用每层 3.05 米，部分办公、商业和学校采用 3.75 米，其他多为 3.2 米。层间距与实际住宅可能有差异。模型显示到小数点后两位只是为了保留数据。

在同时有 OSM 标高与匹配 CBMF 高度的样本里，排除明确估高标签、地标修订、带父编号或非零起高的分部及不足 2.5 米的地图标高后剩 1,520 对。其中 283 对轮廓交并比至少为 0.65，两套楼高绝对差的中位数为 6.65 米，平均值为 9.74 米。来源之间会有冲突，尤其高层。样本未按全市抽取，不能外推成实测精度或建筑覆盖率。结果见 checks/source_comparison.json。

## 地标与住宅实例

- 春熙路 IFS 1 至 4 号塔的高度依次采用 247、247、188 和 198 米。前两栋原图标注 248 米，原值保留在 tagged_h。层数另取地图标签，资料口径可能不同。为消除地表模型在裙房下的凹陷，IFS 中心附近 181 米内改用周边环带高程中位数，至 306 米渐变返回原地形。 [The Skyscraper Center](https://www.skyscrapercenter.com/complex/876)
- 天府国际金融中心双塔按 218 米、各自轮廓与斜屋面建模。浏览器用纹理近似金属网。 [交子公园金融商务区](https://www.cdjrc.com/product/146.html)
- 环球中心主体最高按约 100 米建模。波形屋面、玻璃拱顶的剖面是根据地图分部拟合的近似曲线。 [成都市楼宇经济促进会](https://www.cabep.com.cn/2200/11366/198794)
- 天府熊猫塔按地图分部的顶部和起始高度叠合，材质和颜色简化。 [OSM 主体](https://www.openstreetmap.org/way/1346091164)
- 安顺廊桥按场地轴线和 81 米桥长建立三孔桥及两层楼阁。设计院网页写宽 6 米，通桥报道写 23 米，口径尚未厘清。模型桥面最宽约 21.6 米，桥拱、楼阁和屋檐的尺寸均为近似值，保留在独立地标网格中。 [市政设计院](https://www.cdmedi.com/contents/36/471.html) · [成都商报通桥报道](https://news.sina.com.cn/s/2003-08-04/0524498223s.shtml) · [地图轮廓](https://www.openstreetmap.org/way/842690147)
- 长城园 10 幢的地图轮廓面积约 511.95 平方米，标记为 22 层，按住宅层高推算为 67.1 米。街区样例内的长城园 1 至 12 幢各自独立。 [10 幢地图记录](https://www.openstreetmap.org/way/462704901)

## 在建地标的独立图层

city/Construction.glb 与整城坐标一致，可单独导入。它以两处 OSM 在建轮廓为底，记录公开报道中的节点与估计形态。浏览器默认显示，图层里可关闭。两处不计入基础建筑表或住宅统计。点击时可分别看到模型高度、规划楼高与参考月份。楼板间距、核心筒轮廓、斜率、脚手架和立柱均为施工示意。不能用来判断当日施工进度。

- 绿地蜀峰 T1 参考 2026 年 11 月外框到 90 层、突破 400 米的消息，模型停在约 400 米。规划 468 米。 [中建西部建设供稿](https://news.10jqka.com.cn/20261123/c682117740.shtml) · [地图轮廓](https://www.openstreetmap.org/way/654605329)
- 中海天府中心参考 2026 年 9 月底主体 67 层、钢柱至 69 层的现场报道。按阶段楼层比例近似主体 320 米、外钢柱 330 米。核心筒按报道中的顶升进度示意至 365 米，这一数值属模型推断。规划 489 米，不将施工平台或许可上限当作实测楼高。 [中建钢构项目说明](https://zjgg.cscec.com/xxgk/jbxx/202306/3680845.html) · [现场记录](https://feng.ifeng.com/c/8wqIKNrHsCH) · [项目阶段信息](https://news.sina.com.cn/o/2026-09-17/doc-inisczpy9083747.shtml) · [地图轮廓](https://www.openstreetmap.org/way/1441617090)

## 初版可视化的近似部分

门窗、玻璃幕墙和外墙色为程序示意。浏览器对较大、非高层且植被干扰较小的部分屋顶参考了 2021 年影像的中心像素，约 88.2 万条记录的混色权重大于 0.02。树冠是由树木覆盖类别、植被指数和避让规则生成的分布样本。道路和铁路来自矢量，部分宽度按车道或等级换算，桥面高程由等级与相接路段推算。大部分平面路网和水面已烘焙到地表纹理。普通屋面多为平顶，室内、精细外墙、每棵树的位置及地下空间均未复原。模型可用于浏览和编辑，不能代替工程测量或导航。
