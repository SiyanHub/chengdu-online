# 宽窄巷子 · 步行地块

在宽巷子东口面向西北入巷，右手进二号院。沿两池之间走入后厅，左转走十七级踏步，再按原路回到街面。继续往西可走恺庐斜门，穿入天井后从另一扇门出来。门外临街茶席有两桌四凳，靠近桌前凳子时按游戏提示入座。桌凳由场景提供，茶具与动作由运行时提供。

本地投影单位为米，世界东、北方向与全城一致。建筑外框、巷线、标注点及地面高程来自项目数据。老宅内部、门窗、招牌、树木配置与开门状态是可玩的复原猜想，不代表测绘结果、当前商户名录或现实通行许可。

## 位置和判据

- 路线沿 [宽巷子](https://www.openstreetmap.org/way/355848641)、[窄巷子](https://www.openstreetmap.org/way/188099179) 和 [井巷子](https://www.openstreetmap.org/way/306455471) 三条地图线，连通六处支巷。原始线长约 408.95、386.96、338.16 米。精细铺装延伸约 400.35、378.51、329.05 米，街口留与旧路衔接的空隙。
- 参考 [街区研究](https://www.kchance.com/LandingPage/CityCulture3.html) 与 [川西街巷建筑记录](https://www.sxdaily.com.cn/2020-12/18/content_8813508.html) 估算宽巷子及窄巷子的典型尺度，石板主体宽度分别取 7.02、4.68 米。井巷子按可用空间取 5.71 米。宽度是建模参数。原图道路的宽度有默认值，局部道路中线也偏向墙角。铺面与边沟在少数地段向另一侧平移，最大约 1.56 米。原路网未动。
- 53 个 OSM 外轮廓及其原高度来源均保存在 [模型清单](../checks/kuanzhai/model.json) 和 [输入快照](../checks/kuanzhai/source.json)。仅替换缺乏明确楼层或高度的估计值，低檐门房及木楼按常见一至二层推测，保留外框折角。其内有 45 个外框能放置共 57 个推测天井。单一外框可跨前后院，天井数和实际院落数不能等同。
- 两处 [CBMF](https://zenodo.org/records/18595960) 遥感小轮廓与通道冲突。c4194944 压到 [横巷](https://www.openstreetmap.org/way/355848638)，c1603139 挡住窄巷子一处院门。将原平面保存在木廊上方，廊下开放。未把原估高 12.07、5.54 米当作实测值。街区筛查还参考了 [CHRUC](https://doi.org/10.6084/m9.figshare.35011330.v1) 覆盖类别和 [树冠高程](https://ai.meta.com/ai-for-good/datasets/canopy-height-maps/)，它们无法可靠辨识窄小院墙、窗洞和单根树干。
- [宽巷子西侧门点](https://www.openstreetmap.org/node/11846079901) 和 [东侧门点](https://www.openstreetmap.org/node/11846079902) 只记录有门。采用收拢门扇代替运行时横杆。仅在本地块显示时通过节点的 roadspace 遮住两根通用杆。按推断树冠大小和门前净空微调五处树心，原木植瓦片索引、坐标及替代坐标均见 `kuan_lanes.py` 的 SHIFTED 表。用 openings 和 planting 同步切换，原瓦片未覆盖。
- 东入口门墙、巷标、檐口和悬灯参考 [街区导览](https://www.eastchinatrip.com/kuan-zhai-alley-chengdu-guide/) 与 [现场照片](https://www.onewedesign.cn/share/315.html) 另行绘制。没有导入照片纹理。铺装、竹景、灯笼和匾额都是真实几何，字形来自项目内 Noto 字体。店铺门牌、建筑材料、照明与工作时段均未逐户核对。

## 可辨认的院落

1. [宽巷子二号院](https://www.honor.com/cn/retail/store015/) 的 [位置点](https://www.openstreetmap.org/node/14232235897) 落在 w1275912223。按 [设计团队说明](https://www.gooood.cn/en/honor-flagship-store-by-honor-retail-design-studio.htm) 做了玻璃木窗、金钱纹、前低后高、轴线镜水、竹景、水帘、五米高展示空间及北侧茶咖台。左梯右坐阶的关系有资料依据，具体柱网、楼梯级数、陈设和动线是推测。仅展示可走的部分，画框与器形均自行设计。
2. [恺庐报道](https://cbgc.scol.com.cn/news/7029175) 支持青砖斜门。结合门牌顺序和 [转角外框](https://www.openstreetmap.org/way/1275912245) 选择斜门位置。门名、约 45 度转向和檐下圆拱作为识别特征，具体归属、现状和通向街面的第二个门待核实。
3. [三只耳位置点](https://www.openstreetmap.org/node/3579524742) 用于定位一处老院，鱼池和青砖门楼按历史资料推演。沿 [拴马石位置](https://www.openstreetmap.org/node/14213426413) 放置石环与原创铜色马首。依据 [人民日报海外版](https://paper.people.com.cn/rmrbhwb/pc/content/202502/11/content_30055855.html) 和 [新华网](https://sc.news.cn/20250812/62de168210e446e9bf66fe89ea929761/c.html) 的街巷记录，沿井巷子南侧分段表现旧砖、城廓、漏窗与井台。砖墙的实际图像和长度没有逐块复刻。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，遵循 ODbL。地块快照保留来源编号。原地形、遥感和字体沿用项目各项授权。

## 重建与检查

在工程根目录运行以下命令。前三步只读已有快照、地形片段、字体和代码，不需重烘全城。不要在清理原始 GIS 缓存后运行 `kuan_data.py`，它仅用于重新采集快照。

```powershell
$env:PYTHONUTF8 = '1'
.venv/Scripts/python.exe scripts/kuanzhai.py
.venv/Scripts/python.exe scripts/kuan_audit.py
```

生成器仅写入自己的 GLB 和审计清单。55 条 replaces 随场景按需生效，卸载本地块即可回到原有外壳。审计调用与运行时相同的 WalkGrid 和 glTF Validator，优先读散文件，也支持从 `city/library` 的 ZIP 读取单个瓦片。设置 `KUAN_FORCE_LIB=1` 可优先验证已封装的资源。以 [walk.json](../checks/kuanzhai/walk.json) 的 sources 检查实际测试图层。

启动本地服务后可检查第一人称交互。默认测试地址是 127.0.0.1 的 18761 端口，允许通过 VIEWER 指定入口。默认内存构建最新版前端，若尚未登记本地块则仅向测试页临时注入。在已发布前端设置 PUBLIC_BUILD=1 可直接测试正式包。

```powershell
$env:KUAN_WALK='1'
.venv/Scripts/python.exe scripts/kuan_preview.py east water stairs kailu tea
$env:HOUR='night'
.venv/Scripts/python.exe scripts/kuan_preview.py kuan
```

[静态通行检查](../checks/kuanzhai/walk.json) 覆盖三主巷、六连巷、36 个外框中的 42 处可穿门洞、两侧偏移路线、原地图线和二号院登阶路线。170 条路线共 56,791 次采样，均通过。四处茶席另测凳面、杯托和入座前站位。[桌面控制器测试](../checks/kuanzhai/controller.json) 以固定时间步触发实际 W 键逻辑、碰撞与视点升降，东口往返二号院后登楼再穿过斜门，累计约 191 米。它是浏览器中的指定路径测试，未覆盖所有角落或真实手机帧率。

实机截图见 [东口](../checks/kuanzhai/east.jpg)、[镜水院](../checks/kuanzhai/water.jpg)、[坐阶](../checks/kuanzhai/stairs.jpg)、[恺庐](../checks/kuanzhai/kailu.jpg)、[茶摊](../checks/kuanzhai/tea.jpg) 与 [夜巷](../checks/kuanzhai/night-kuan.jpg)。
