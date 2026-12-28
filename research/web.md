# 蓉城漫游网页版

在电脑或手机上，选择任一张街区卡片。点「进入街区」从推荐机位开始，点「地图选点」直接选择步行或上车位置。进入后按 **B** 换街区。返回键可以回到进入时选中的卡片。支持方向键、Home、End、回车和触屏。

街区封面均用游戏画面截取。封面页加载图片和字体，不加载引擎与三维模型。选择街区后，浏览器按需获取该场景的模型、共用资源、灯光环境和当前所需字形。进度条和封面上标示的是该场景的压缩模型大小，1 MB 按一百万字节计。需要支持 WebGL 2 与 DecompressionStream 的浏览器。桌面版可以离线运行。

## 构建

从源码运行 `npm ci` 和 `npm run pages` 会生成 `dist/pages` 和 `dist/pages-files.json`。没有 Rust 核心时可用兼容计算路径预览。开发环境需使用本地 HTTP 服务。

正式构建先用 Python 3.14 或以上版本按[仓库说明](../README.md)打包 Windows 版。网页复用其包含路径映射的 WebAssembly 文件和许可文件。以下步骤在 PowerShell 中执行。

```powershell
$env:DEMO_WASM = 'dist/jinli/viewer/next/engine.wasm'
npm run pages
python scripts/verify_pages.py
python scripts/check_pages.py cover-check.mjs
python scripts/check_pages.py district-switch.mjs jinli caotang nature home resblock24 resblockflamenco kuanzhai town daci east
python scripts/check_pages.py wing-watch.mjs
python scripts/check_pages.py journal-layout.mjs
python scripts/check_pages.py poem-walk.mjs
$env:FOCUS = 'caotang'
python scripts/check_pages.py cover-check.mjs
```

`verify_pages.py` 基于桌面包的独立文件清单检查网页资源，将每个场景解压，与 Windows 包内的 GLB 逐字节比较。发布时只使用校验过的清单内文件。清单外可能有旧版带内容指纹的文件，不能直接把整个构建目录同步上去。

`check_pages.py` 在本机随机端口挂载仓库子路径，仅提供清单列出的文件。封面测试检查五种窗口，分别从桌面端和模拟触屏进入地图和望远镜，核对请求范围。设置 `FOCUS=caotang` 时以草堂为目标，在触屏模式下操作摇杆走到正门并打开第一题。页面按内容摘要为入口脚本、样式和 WebAssembly 增加版本参数，减少发布后沿用旧缓存的机会。街区切换测试检查存档、场景请求与交互。自动化测试不能代替实体手机体验。
