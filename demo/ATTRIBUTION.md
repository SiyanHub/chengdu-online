# 蓉城漫游 · 场景来源

本项目以公开建筑资料、轮廓和程序几何制作模型。式样、色彩、门窗、陈设、灯光、室内与屋顶含推演。公开版包含十一个模型文件，分别装配为十个独立游戏场景，使用场景局部米制坐标。虚构的外围街坊、绿地、道路、列车运行和人物活动为游戏体验而设计。未附全市路网、遥感底图、行政边界或楼栋索引。

## 资料及修改

部分建筑参考 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的建筑轮廓、轴线及点位。OpenStreetMap 数据按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。几何调整和游戏布景方法见[建筑脚本](https://github.com/SiyanHub/chengdu-online/tree/main/scripts)、[锦里与廊桥转换](https://github.com/SiyanHub/chengdu-online/blob/main/demo/extract.mjs)、[其余街区转换](https://github.com/SiyanHub/chengdu-online/blob/main/demo/districtArt.mjs)和[街区布景](https://github.com/SiyanHub/chengdu-online/blob/main/demo/districts.mjs)。局部模型经平移，桥身按游戏轴线旋转。成品几何、配套道具与互动锚点见[独立场景素材](https://github.com/SiyanHub/chengdu-online/tree/main/demo/art)。

- [锦里和武侯祠](https://github.com/SiyanHub/chengdu-online/blob/main/research/wuhou.md)
- [洛带古镇及客家院落](https://github.com/SiyanHub/chengdu-online/blob/main/research/town.md)
- [七一城市森林花园](https://github.com/SiyanHub/chengdu-online/blob/main/research/home.md)
- [宽窄巷子](https://github.com/SiyanHub/chengdu-online/blob/main/research/kuanzhai.md)
- [大慈寺与太古里](https://github.com/SiyanHub/chengdu-online/blob/main/research/daci.md)
- [成都东站乘车](https://github.com/SiyanHub/chengdu-online/blob/main/research/station.md)
- [东站建筑与股道](https://github.com/SiyanHub/chengdu-online/blob/main/research/east.md)
- [杜甫草堂、八处诗笺与古籍出处](https://github.com/SiyanHub/chengdu-online/blob/main/research/caotang.md)
- [成都自然博物馆与地形沙盘](https://github.com/SiyanHub/chengdu-online/blob/main/research/nature.md)
- [华润二十四城一期](https://github.com/SiyanHub/chengdu-online/blob/main/research/resblock.md)
- [龙湖弗莱明戈一期](https://github.com/SiyanHub/chengdu-online/blob/main/research/resblock_flamenco.md)
- [路口与模拟车流](https://github.com/SiyanHub/chengdu-online/blob/main/research/intersections.md)
- [茶馆听牌规则与实现](https://github.com/SiyanHub/chengdu-online/blob/main/research/tea.md)

博物馆沙盘将 [Mapzen Terrain Tiles](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) 重采样和分级着色。GMTED2010 和 SRTM 数据来自美国地质调查局 USGS。数字望远镜、翼龙与陈列品为游戏建模，拍照和取景评分由游戏设计。

全城版的地形经地表高度平滑、插值、局部截取。试玩版只保留承托建筑的小块相对高度，并过渡到游戏外圈。地形产品与数据致谢见 [Copernicus DEM](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)。

Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.

全城工程曾用建筑及地表数据辅助判断重叠关系、场地与估高。作者、年份、变换方法及来源见[市域资料记录](https://github.com/SiyanHub/chengdu-online/blob/main/SOURCES.md)。包括 Zheng 等的 [CBMF v2](https://zenodo.org/records/18595960)、Fu 等的 [CHRUC](https://doi.org/10.6084/m9.figshare.35011330.v1) 及 [Meta 与 WRI 的 CHMv2](https://github.com/awslabs/open-data-registry/blob/main/datasets/dataforgood-fb-forestsv2.yaml)。Source imagery for CHM © 2016 [Vantor](https://vantor.com/product/vivid/mosaic/)。按相应项目的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 条款署名。相关网页和建筑照片仅作资料核对，未打入场景。

## 材质、光照与依赖

街面贴图和环境光来自 [Poly Haven](https://polyhaven.com/license)，按 CC0 1.0 提供。逐项名称、链接与校验值见随包 `city/v2/material/sources.json` 和 `city/v2/sky/sources.json`。Three.js、Lucide 说明分别见 `viewer/THREE-LICENSE.txt` 与 `viewer/LUCIDE-LICENSE.txt`。字体及相应许可见 `viewer/fonts/`。网页将这两份说明和 `fonts/` 放在页面根目录下。Windows 包还附有 `THIRD-PARTY.txt`，列出 Rust 依赖、[WebView2 绑定](https://github.com/wravery/webview2-rs)和 [WebView2 加载器](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.3800.47)的许可。
