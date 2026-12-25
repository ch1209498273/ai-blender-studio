# AI Blender Studio · v0.1.1

**把一句创作想法变成可编辑、能复查的 Blender 工程。**

从第一张参考照片到一次连续的摄影机运动，创作者决定想看见什么，AI 协助查证、搭建、渲染和复验。这里开放三个 Codex Skills 与一套可独立运行的小样工具。

**[在线试审镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)　[复制 Codex 指令](https://ch1209498273.github.io/ai-blender-studio/#skills)　[只下载技能包 ↓](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip)　[看《1871：黄鹤楼下》](https://ch1209498273.github.io/ai-blender-studio/)**　[English](README.en.md)

## 第一次用，做一件看得见的事

**有 Codex**　打开一个项目，复制下面整句话发送。它会在当前项目添加技能，并试查一段 3 秒的合成相机轨迹。无需先装 Blender。

```text
请从 https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.1.1/ai-blender-studio-skills.zip 下载并检查技能包，解压后只把缺少的三个技能目录复制到本项目的 .agents/skills，保留已有文件。读取 .agents/skills/blender-shot-review/SKILL.md，运行内置相机练习，告诉我复看哪几帧。
```

**手边没有 Codex**　直接[打开镜头体检](https://ch1209498273.github.io/ai-blender-studio/try.html)，点击播放，对比急转和缓转。也可以拖动提示线，或选自己的相机 JSON、PNG 序列、视频。网页在浏览器内处理文件。视频可以记时间点，检查相机转速需要轨迹数据。

**想做三维场景**　[下载 ZIP](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip) 并解压。Windows 双击 `Start-Windows.cmd`，按 **2** 做黄昏、**3** 做白天、**4** 把技能装到自己的项目、**5** 准备史料练习。菜单需要 Python 3.11+，生成场景需要 Blender 4.5 LTS。也可以运行 `python start.py --create dusk`。[安装与常见问题](SKILLS.md)

|黄昏掌灯 · `dusk`|天光入巷 · `day`|
|---|---|
|![黄昏雨巷](docs/media/lantern-dusk.webp)|![白天雨巷](docs/media/lantern-day.webp)|

这是同一套入门场景的两张实渲图。工程中可编辑店铺、灯笼、石板和摄影机。运行后打开 `runs/lantern-dusk/lantern.blend` 或同目录的 `preview.png`。

[![从城墙方向看同治黄鹤楼的三维复原](docs/media/study.webp)](https://ch1209498273.github.io/ai-blender-studio/)

## 这套工作流用在了哪里

《1871：黄鹤楼下》从开市的武昌街巷起步。先看街坊做活，再走近三层木楼，沿四跑木梯登顶，最后在两扇窗间看江上的帆。

|00:00 · 街巷开市|02:18 · 拾级而上|03:03 · 西窗望江|
|---|---|---|
|![街巷](docs/media/street.webp)|![木梯](docs/media/steps.webp)|![江帆](docs/media/river.webp)|

**3 分 15 秒 · 4,680 帧 · 24 fps · 连续一镜。** 母版 1920×1080，默认播放完整时长的 1280×720 环境声版。网速慢时可在播放器切换为 [360p 省流版](https://ch1209498273.github.io/ai-blender-studio/?lite=1)，支持 WebM 的浏览器可用。打开[作品站](https://ch1209498273.github.io/ai-blender-studio/)，既能分段起播，也可以拖动对照历史照片和模型。页面自带中英文切换。[复原手记](CASE_STUDY.md)记录了参考资料、取舍和待改进的地方。

项目开源范围包括制作工具、技能、流程说明和可复现实验。影片、剧照与历史照片各有独立的使用范围。**完整黄鹤楼工程、原始资产、配音和母版没有放入仓库。** 演示程序生成独立的小场景，不会生成整座黄鹤楼。

## 三个可以直接叫到的助手

在安装过技能的项目，或直接在本仓库根目录打开 Codex。选下面任一句。输入 `# AI Blender Studio · v0.1.1

**把一句创作想法变成可编辑、能复查的 Blender 工程。**

从第一张参考照片到一次连续的摄影机运动，创作者决定想看见什么，AI 协助查证、搭建、渲染和复验。这里开放三个 Codex Skills 与一套可独立运行的小样工具。

**[在线试审镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)　[复制 Codex 指令](https://ch1209498273.github.io/ai-blender-studio/#skills)　[只下载技能包 ↓](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip)　[看《1871：黄鹤楼下》](https://ch1209498273.github.io/ai-blender-studio/)**　[English](README.en.md)

## 第一次用，做一件看得见的事

**有 Codex**　打开一个项目，复制下面整句话发送。它会在当前项目添加技能，并试查一段 3 秒的合成相机轨迹。无需先装 Blender。

```text
请从 https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.1.1/ai-blender-studio-skills.zip 下载并检查技能包，解压后只把缺少的三个技能目录复制到本项目的 .agents/skills，保留已有文件。读取 .agents/skills/blender-shot-review/SKILL.md，运行内置相机练习，告诉我复看哪几帧。
```

**手边没有 Codex**　直接[打开镜头体检](https://ch1209498273.github.io/ai-blender-studio/try.html)，拖动提示线，或选自己的相机 JSON、PNG 序列、视频。网页在浏览器内处理文件。视频可以记时间点，检查相机转速需要轨迹数据。

**想做三维场景**　[下载 ZIP](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip) 并解压。Windows 双击 `Start-Windows.cmd`，按 **2** 做黄昏、**3** 做白天、**4** 把技能装到自己的项目。菜单需要 Python 3.11+，生成场景需要 Blender 4.5 LTS。也可以运行 `python start.py --create dusk`。[安装与常见问题](SKILLS.md)

|黄昏掌灯 · `dusk`|天光入巷 · `day`|
|---|---|
|![黄昏雨巷](docs/media/lantern-dusk.webp)|![白天雨巷](docs/media/lantern-day.webp)|

这是同一套入门场景的两张实渲图。工程中可编辑店铺、灯笼、石板和摄影机。运行后打开 `runs/lantern-dusk/lantern.blend` 或同目录的 `preview.png`。

[![从城墙方向看同治黄鹤楼的三维复原](docs/media/study.webp)](https://ch1209498273.github.io/ai-blender-studio/)

## 这套工作流用在了哪里

《1871：黄鹤楼下》从开市的武昌街巷起步。先看街坊做活，再走近三层木楼，沿四跑木梯登顶，最后在两扇窗间看江上的帆。

|00:00 · 街巷开市|02:18 · 拾级而上|03:03 · 西窗望江|
|---|---|---|
|![街巷](docs/media/street.webp)|![木梯](docs/media/steps.webp)|![江帆](docs/media/river.webp)|

**3 分 15 秒 · 4,680 帧 · 24 fps · 连续一镜。** 母版 1920×1080，仓库有完整时长的 1280×720 环境声版。打开[作品站](https://ch1209498273.github.io/ai-blender-studio/)，既能分段起播，也可以拖动对照历史照片和模型。页面自带中英文切换。[复原手记](CASE_STUDY.md)记录了参考资料、取舍和待改进的地方。

项目开源范围包括制作工具、技能、流程说明和可复现实验。影片、剧照与历史照片各有独立的使用范围。**完整黄鹤楼工程、原始资产、配音和母版没有放入仓库。** 演示程序生成独立的小场景，不会生成整座黄鹤楼。

## 三个可以直接叫到的助手

 看不到技能时，可重新打开 Codex，或让它直接读相应目录的 SKILL.md。

|场景|试着这样说|
|---|---|
|[制作和资源检查](.agents/skills/ai-blender-studio/SKILL.md)|`$ai-blender-studio 生成一份黄昏雨巷，给我可编辑工程和渲染图。`|
|[连续镜头审片](.agents/skills/blender-shot-review/SKILL.md)|`$blender-shot-review 试跑内置转角练习，列出转速峰值与复看帧。`|
|[史料复原](.agents/skills/historical-scene-research/SKILL.md)|`$historical-scene-research 用附带的黄鹤楼资料，列一页复原台账。`|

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

[GPL-3.0-or-later](LICENSE) 适用于代码与技能，原创说明文档按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享。独立铜球与雨巷小样数据按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 开放。案例影片和剧照保留权利。完整范围与第三方出处见 [NOTICE](NOTICE.md)。
