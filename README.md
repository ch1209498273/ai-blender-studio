# AI Blender Studio · v0.1.0

**把一句创作想法变成可编辑、能复查的 Blender 工程。**

从第一张参考照片到一次连续的摄影机运动，创作者决定想看见什么，AI 协助查证、搭建、渲染和复验。这里开放三个 Codex Skills 与一套可独立运行的小样工具。

[English](README.en.md) · [开始使用 Skills](SKILLS.md) · [观看环境声版](docs/media/wuchang-1871.mp4) · [复原手记](CASE_STUDY.md) · [使用范围](NOTICE.md)

[![从城墙方向看同治黄鹤楼的三维复原](docs/media/study.webp)](docs/media/wuchang-1871.mp4)

## 先看作品，再试工作流

《1871：黄鹤楼下》从开市的武昌街巷起步。先看街坊做活，再走近三层木楼，沿四跑木梯登顶，最后在两扇窗间看江上的帆。

|00:00 · 街巷开市|02:18 · 拾级而上|03:03 · 西窗望江|
|---|---|---|
|![街巷](docs/media/street.webp)|![木梯](docs/media/steps.webp)|![江帆](docs/media/river.webp)|

**3 分 15 秒 · 4,680 帧 · 24 fps · 连续一镜。** 母版 1920×1080，仓库有完整时长的 1280×720 环境声版。下载仓库后直接打开 [docs/index.html](docs/index.html)，既能分段起播，也可以拖动对照历史照片和模型。页面自带中英文切换。GitHub 文件页若只显示源码，请在下载后的目录打开 HTML。

项目开源范围包括制作工具、技能、流程说明和可复现实验。影片、剧照与历史照片各有独立的使用范围。**完整黄鹤楼工程、原始资产、配音和母版没有放入仓库。** 演示程序生成独立的小场景，不会生成整座黄鹤楼。

## 三个可以直接叫到的助手

在 Codex 中将**仓库根目录**作为项目打开。从下列三句话里选一句开始。仓库内的技能无需全局安装。脚本所需环境见[安装与调用](SKILLS.md)。

|场景|试着这样说|
|---|---|
|[制作和资源检查](.agents/skills/ai-blender-studio/SKILL.md)|`$ai-blender-studio 检查本机资源，生成网格共享小样，对比两份工程和画面。`|
|[连续镜头审片](.agents/skills/blender-shot-review/SKILL.md)|`$blender-shot-review 检查 docs/media/wuchang-1871.mp4，应有 4680 帧、24 fps、720p 和音轨。`|
|[史料复原](.agents/skills/historical-scene-research/SKILL.md)|`$historical-scene-research 结合旧照与登楼记，说明哪些细节有直接证据，哪些是艺术补全。`|

## 不使用 AI 也能跑的小实验

安装 Blender 4.5 LTS 和 Python 3.11+，在仓库根目录执行以下 PowerShell 命令。如果 Blender 已在 PATH 中，可跳过设置 BLENDER_EXE 的一行。

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
& $py $studio doctor
& $py $studio demo
```

打开 `runs/demo/shared.blend`，选中一个铜球，进入编辑模式。移动一个顶点时另外两球会同步改变。对照 `copies.blend` 可以看到差别。若要保留实验修改，另存副本。默认预览用 CPU，单块 NVIDIA 显卡可另试 `--device optix`。

|本次小样 · Blender 4.5.17 LTS|独立网格|共享网格|
|---|---:|---:|
|实渲画面|![独立网格](docs/media/copies.webp)|![共享网格](docs/media/shared.webp)|
|独立存储的面数（含地面）|13,825|4,609|
|未压缩工程大小|1,817,430 B|899,946 B|

本次小样体积减少 **50.48%**。640×360、Cycles 12 采样、同一机位的 RGB 最大通道差为 2/255。网格共享并不保证渲染提速，节省幅度也不能直接套用到别的工程。复制版的 `review` 正是重复几何被识别的结果。

## 做一段自己的镜头

1. **确定问题**。从单张参考图出发，列出能看清的结构、看不见的地方和需要创作者决定的取舍。
2. **保留完整空间**。按空间分区、链接资产。先看主镜头，再换到侧后方检验。原件只读，工程另存。
3. **先用小样付出试错成本**。审查贴图、基础网格、修改器、模拟和缺失依赖。只渲染少量代表帧，保留可比的改动前后图。
4. **按帧复验**。看正常速度下的走位，再检查相机峰值。输入变化会产生新的预览目录，损坏的预览帧可以单独补算。

详见 [CLI 操作、资源边界与报告](WORKFLOW.md) 和 [贡献与验证](CONTRIBUTING.md)。在 Windows、Python 3.12 与 Blender 4.5.17 LTS 环境完成了本地验证。其他平台需要实测。

## 开放范围

[GPL-3.0-or-later](LICENSE) 适用于代码与技能，原创说明文档按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享。独立铜球小样数据按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 开放。案例影片和剧照保留权利。完整范围与第三方出处见 [NOTICE](NOTICE.md)。
