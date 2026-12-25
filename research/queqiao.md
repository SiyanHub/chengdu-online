# 三道堰鹊桥

在三维图中搜索「鹊桥」或 w1149685190。三张机位分别对着柏条河桥洞、廊下翼角和入口。上游和下游的水位在远处接回地形。关闭精细地标后，用简化的桥上体量和边柱保持桥面通畅。

## 尺度与依据

- 根据 [郫都区融媒体中心的报道](https://m.thepaper.cn/newsDetail_forward_18134974)采用三孔和四层。长轴按 [桥上建筑](https://www.openstreetmap.org/way/1149685190) 定位，外轮廓平面积约 1,310.58 平方米。桥楼长约 75 米，宽约 17 米。 [桥面](https://www.openstreetmap.org/way/1149685189) 的起讫点用来估算横向车道位置和两端接坡。桥身约 81.6 米，两岸另有引道。
- [上游](https://www.openstreetmap.org/way/1300691143)和[下游](https://www.openstreetmap.org/way/1300691146)水系取两个面并集，将共边消去。靠桥台的局部滩地按影像比例建模。地形中可切换的局部河槽来自脚本 queplot.py、foundation.py 和 surface_model.py。
- [白天正侧面](https://www.huitu.com/photo/show/20180124/135643399060.html)用于比较两桥墩、第一层柱网、二层挑檐和两组高阁的间距。[桥头](https://www.huitu.com/photo/show/20240801/092424245200.html)用于估计檐下过车孔、柱距与匾额位置。[斜侧夜景](https://www.huitu.com/photo/show/20200510/154216973018.html)和[桥拱灯色](https://www.huitu.com/photo/show/20180228/140005710050.html)用于观察夜间轮廓和配色。只观察网上公开的样图。模型中的几何、材质、灯光均在本地建立，未嵌入原照片。
- 模型的基础高程比 500 米参考面高 54.67 米。车行面在本地基准上方约 2.06 米，水面低于车行面约 7.72 米。最高点含避雷针，距当地基准约 17.37 米。最小车道设计宽约 6.2 米。为使车道经由桥孔连续通过，桥上中线对准两排内柱，在两岸引坡处平滑返回原道路走向。这些值均为建模用的推算，不代表实测水位、通行限高或导航结果。
- 梁柱、门窗、屋面后侧、回廊、铺装、灯带和绿化存在推断。各年代资料不同，实际店铺、植被、设施及道路通行状态可能已变化。没有室内测绘。

## 复建

在本项目根目录启用项目的 Python 环境。先运行 scripts/queplot.py 存储河道区域，依次运行 scripts/transport.py keys -3_5 和 scripts/surface_model.py keys -3_5。再运行 scripts/queqiao.py --commit 生成 city/v2/places/queqiao.glb，并更新 research/revisions.json 中的桥楼记录。最后按主文档重建建筑、空间索引与浏览器包。
