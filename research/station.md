# 东站发车独立章节

本地浏览器试玩包通过 `?district=east` 查看东站。直接乘车用 `?district=east&play=rail`，也可在 `?district=east&spot=3&walk` 从南进站口走进候车厅，到 B15 检票。按 F 或点击操作按钮检票，在站台按 W 或推前摇杆走到黄线内的橙色圆环。再次操作后等车开门、上车，乘车时可切换窗边和过道视角。中途退出没有车票，完成全段后送回检票口并记录车票。

## 布景和运行方式

- 站房、雨棚、东西广场、邻近建筑和静态车组来自此前的[东站模型](east.md)。独立章节使用打包时平移到局部舞台的 `demo/art/east.glb.br`。页面只请求本站一个地标模型，车站不依赖全城地形、街道归档、经纬度、班次或在线服务。
- [章节入口](../demo/station.mjs)设置六组看景和步行位置。[出发层](../demo/stationStreet.mjs)按站房入口和雨棚间隙铺设新路面、落客区、连接平台、街灯和背景街坊。[站场](../demo/stationRails.mjs)根据舞台中十四座岛式站台生成二十六条模拟股道、枕木、道砟、信号和护栏。为给列车留出站房下方的空间，平滑了站台中段的高度变化。
- 15 道独立纵断面包含 905 个等间距采样。车厢和车门附近的过渡踏板跟随该纵断面，进站时隐藏同轨道静态展示车，离开时恢复。乘车流程复用 [StationRide](../viewer/next/eastRide.mjs)、[TrackProfile](../viewer/next/eastRideTrack.mjs)、[EastTrain](../viewer/next/eastRideModel.mjs) 以及 WebAssembly 中的 `cd_east_platform`、`cd_east_train`。全城版仍按原来的街道网格采样轨道。
- 站前道路、站场衔接和乘车时序均为游戏布置。列车只在该场景中行驶，不能用于查车、真实乘车指引或工程测量。

## 验收

2026-12-28 在 Windows 本机浏览器包运行。可从项目根目录复测，每条命令独立启停本地服务。

```powershell
node demo/build.mjs
$env:TOUCH='0'
.venv/Scripts/python.exe -u scripts/check_demo.py station_check.mjs
.venv/Scripts/python.exe -u scripts/check_demo.py station_ride.mjs
$env:TOUCH='1'
.venv/Scripts/python.exe -u scripts/check_demo.py station_check.mjs
.venv/Scripts/python.exe -u scripts/check_demo.py station_ride.mjs touch
```

| 检查 | 本地验收结果 |
| --- | --- |
| 1200 × 752 桌面与 390 × 844 触屏模拟 | 六个看景入口和六处步行落点全部通过，横向修正均为 0，最大竖向偏差约 0.026 米 |
| 南进站口到 B15 | 用正常步行碰撞逐步通过入口，抵达 17.1 米高的候车层并出现检票操作 |
| 南出发层叫车 | 桌面测试中车辆停在距道路中心约 5.26 米的外侧车道，能够上车、加速并下车 |
| 列车净空与踏板 | 在局部纵坐标 −430 到 430 米每隔 0.5 米对七个横断面取样点检测模型三角面，车顶以上最小采样间隙约 1.11 米，停车时踏板两端高差约 0.04 米 |
| 1264 × 792 桌面键盘与 390 × 844 触屏乘车 | 两轮都完成检票、退出重试、候车、进站、开门、登车、切换两种视角、返回 B15 和车票加一。触屏还验证了夜景和倍速 |
| 全城版回归 | 用全城源码在本机页面复测键盘乘车，通过原有 `scripts/east-ride.mjs` 的流程 |

[西广场游戏画面](../checks/demo/station-look-0.jpg) · [南侧站台游戏画面](../checks/demo/station-look-3.jpg)

测试使用本机 Chromium WebGL 和打包的 Rust WebAssembly。乘车关键帧之间加速推进正常模拟，步行和叫车检查使用相同的游戏控制器。触屏结果来自浏览器设备模拟，未验证实体手机。上方净空结果仅覆盖列车所经模型的采样点。
