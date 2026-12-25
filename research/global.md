# 新世纪环球中心与锦城广场

场地坐标以工程原点东向 −294 米、北向 −9799 米为中心。沿建筑长边向北的轴在工程东轴逆时针 91.6° 方向。前场位于东侧，酒店在南侧。浏览器以最高点标识这栋建筑，可查 r9109042。世界单位为米，建筑标高从场地局部基准起算，地形与室外地坪之间留有台阶。整个模型用于外观浏览，未复原内部商场、游乐场、客房与地下楼层。

## 尺寸和资料

| 部位 | 依据 | 采用的建模方法 |
| --- | --- | --- |
| 外壳 | [同济大学](https://ricem.tongji.edu.cn/65/13/c25184a222483/page.htm)、[建筑外围轮廓](https://www.openstreetmap.org/relation/9109042) | 资料给出主体结构高度约 100 米、最高点 122 米、地上 18 层。基座按约 487.2 × 397.2 米，面积只指这一矩形投影。地图上更靠外的一圈近似挑檐，不把挑檐一直拉到地面。 |
| 屋顶 | [精工钢构施工资料](https://www.600496.com/News/detail/id/468)、[江河幕墙工程](https://encw.jangho.com/html/gongchengyeji/guoneigongcheng/2013/0112/233.html)、[穹顶轮廓](https://www.openstreetmap.org/relation/19265450) | 穹顶顶部按同济大学 99.9 米口径。钢构施工资料里的最高 103 米与建筑标高口径有差别，不相加。18 榀横向桁架，最大跨度约 194 米。纵向约 443 米，构件断面、纵向分带和采光单元简化。 |
| 酒店大堂 | [幕墙工程分析](https://www.architechcn.com/news-view-957.htm)、[平面轮廓](https://www.openstreetmap.org/way/1300802573) | 侧面高约 24.5 米，弧面、雨棚与玻璃肋分开建模。南立面的空隙、拱肋、局部石材尺寸结合现场照片估计。 |
| 正门 | [外轮廓](https://www.openstreetmap.org/way/1297696993)、[连廊](https://www.openstreetmap.org/relation/19265451) | 入口上部约 76.5 米，连廊约 73.6 米，均按立面比例推测。 |

## 现场参照与差异

- [2014 年高空影像](https://www.architecturaldigest.com/gallery/famous-architecture-seen-from-outer-space)用于辨认中央穹顶、四周裙房与连廊的关系。[东侧现场照片](https://www.sohu.com/a/397793808_539773)、[楼宇资料](https://www.huanqiuob.cn/)、[正门与广场](https://you.ctrip.com/sight/chengdu104/1483118.html)用于核对波峰、金属收边、外倾窗墙、拱门及主入口的图形。开启窗的具体开合、反射、照明及灯箱图案按场景设定。
- [酒店照片](https://digital.ihg.com/is/image/ihg/intercontinental-chengdu-5164174472-4x3)与[商场南立面](https://m.winshang.com/news706888.html)用于辨认拱顶和雨棚。根据[商业变更报道](https://m.winshang.com/news728832.html)去掉部分旧照中的百货店招。保留导向字样，广告画面使用几何图形重新设计。
- [天府大道航拍](https://j.people.com.cn/n3/2022/1201/c94638-10178841.html)与[停车地块](https://www.openstreetmap.org/way/655211240)用于确定露天停车、草坪与通道分区。不同年份的影像和数据存在时差，车位数与占用率均为场景估计。入口轴线、地铁出入口造型、绿篱、小路、公交棚和灯杆也为示意。与场地不合的旧提取轮廓仅在精细层隐藏，来源模式可查原记录。工程未内嵌上述照片。
- 在[前场检查结果](../checks/v2/park_global.json)中记录每次生成的车位数、与地图路网交叉数、所检查花钵和灯杆占位及相互重叠面积。当前版本 1,164 个车位，493 辆示意停放车，230 处受测设施。检查不涵盖地库及全部城市家具。

## 工程

主模型和前场分别位于 `city/v2/places/globalcenter.glb` 与 `jincheng.glb`。前者通过 `scripts/globe.py` 更新资料和生成外壳，调用 `arcade.py`、`grandshell.py`、`concierge.py`。后者使用 `scripts/jincheng.py` 与 `parkcourt.py`。车辆与树按场景元数据实例化。若尺寸记录有更新，重跑 `build_v2.py keys 0_-2`、`heightfield.py keys 0_-2` 与 `addresses.py`。