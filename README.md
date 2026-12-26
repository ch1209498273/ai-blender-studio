# AI Blender Studio · v0.2.1

**把链接发给 AI，再说你想拍什么。** 你定创意。AI 在 Blender 里建模、布光、做动画，打开实渲检查，修改后用同一镜头复验。工程和每版脚本都留在你手里。

[看《1871：黄鹤楼下》](https://ch1209498273.github.io/ai-blender-studio/)　·　[在线试审镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)　·　[技能包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)　·　[English](README.en.md)

## 第一句，安装

让能读 GitHub、操作本机文件和运行 Blender 的 AI 打开你的创作文件夹，例如在 Codex 里新建一个空项目。发送这一句。

```text
帮我在当前项目安装这个技能 https://github.com/ch1209498273/ai-blender-studio
```

**给负责安装的 AI**　这是三个协作技能。用户要求安装时，先读[安装步骤](SKILLS.md#install)。把[轻量发布包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)解压至项目外的临时目录，核对文件并检查安装脚本，再运行 `python start.py --install "目标项目绝对路径" --guide`。只在空项目补一个创作入口，已有指令和文件保留。读取装好的 `.agents/skills/ai-blender-studio/SKILL.md`，确认可用后让用户直接描述想法。若用户已经给了题材就接着创作。不要默认跑雨巷或要求用户点菜单。

## 第二句，说你想拍什么

```text
我想做一艘在海底送信的小潜艇。把能改的工程和一小段动画给我。
```

题材随你换。只要静帧，也可以说「我想看到月面温室刚刚开花的样子」。有了画面，接着说「让信投进去以后再亮灯」就可以继续。

1. AI 根据你的要求写这次创作专用的场景脚本，实际生成可编辑的 `.blend` 和关键帧。
2. 检查主镜头、侧面或细节，动画另看连续帧。把问题记到具体机位和帧号。
3. 修正后再渲。打开项目最外层的「观看 · 片名.html」，就能看样片、找静帧和可编辑工程。保留整个项目文件夹，页面引用其中的文件。做长片时先看小样，确认再扩大。

需要本机执行能力、Blender 4.5 LTS 和 Python 3.11+（可用 Blender 自带的 Python）。画面自审需要能看图的 AI。工具本身不含大模型。只用网页可以[试审自己的镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)，文件在浏览器内处理。不会自动上传创作。

**已有项目**　[检查我的 .blend](https://ch1209498273.github.io/ai-blender-studio/?task=scene#use)　·　[审看我的镜头](https://ch1209498273.github.io/ai-blender-studio/?task=shot#use)　·　[整理我的史料](https://ch1209498273.github.io/ai-blender-studio/?task=history#use)

## 可选的入门练习

想先确认环境？[下载 ZIP](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip) 后解压，在 Windows 双击 `Start-Windows.cmd`。回车试查镜头，按 **2** 或 **3** 生成下面的独立场景，按 **4** 安装到已有项目，按 **5** 做史料练习。[安装与常见问题](SKILLS.md)

|黄昏掌灯 · `dusk`|天光入巷 · `day`|
|---|---|
|![黄昏雨巷](docs/media/lantern-dusk.webp)|![白天雨巷](docs/media/lantern-day.webp)|

这是同一套入门场景的两张实渲图。工程中可编辑店铺、灯笼、石板和摄影机。运行后打开 `runs/lantern-dusk/lantern.blend` 或同目录的 `preview.png`。

## 直接调用单个技能

[首次安装并选任务](https://ch1209498273.github.io/ai-blender-studio/#skills)　·　[安装与常见问题](SKILLS.md)

已装好技能时，复制任意一条发给 Codex。也可以在本仓库根目录打开 Codex，输入 `$` 选择技能。列表还没刷新时，让它直接读取对应的 `SKILL.md` 即可。

**[搭场景](.agents/skills/ai-blender-studio/SKILL.md)**　直接描述画面，示例题材可替换。

```text
$ai-blender-studio 做一座浮在云层上的气象站，风标随风转动。给我可编辑工程和短片，保留原件。
```

**[查自己的镜头](.agents/skills/blender-shot-review/SKILL.md)**　把相机轨迹 JSON 或 PNG 序列的路径一起发过去。检查 PNG 时附上计划起止帧。

```text
$blender-shot-review 先检查我提供的镜头素材，指出优先复看的帧号和理由。缺少相机轨迹时，只报告能从现有素材判断的问题。
```

**[整理复原依据](.agents/skills/historical-scene-research/SKILL.md)**　随包附带一份公开资料练习。

```text
$historical-scene-research 用随附的黄鹤楼资料，区分三道主檐、木梯级数与顶层陈设的证据，给我一页复原台账。
```

[![从城墙方向看同治黄鹤楼的三维复原](docs/media/study.webp)](https://ch1209498273.github.io/ai-blender-studio/)

## 这套工作流用在了哪里

《1871：黄鹤楼下》从开市的武昌街巷起步。先看街坊做活，再走近三层木楼，沿四跑木梯登顶，最后在两扇窗间看江上的帆。

|00:00 · 街巷开市|02:18 · 拾级而上|03:03 · 西窗望江|
|---|---|---|
|![街巷](docs/media/street.webp)|![木梯](docs/media/steps.webp)|![江帆](docs/media/river.webp)|

**3 分 15 秒 · 4,680 帧 · 24 fps · 连续一镜。** 母版 1920×1080，默认播放完整时长的 1280×720 环境声版。网速慢时可在播放器切换为 [360p 省流版](https://ch1209498273.github.io/ai-blender-studio/?lite=1)，支持 WebM 的浏览器可用。打开[作品站](https://ch1209498273.github.io/ai-blender-studio/)，既能分段起播，也可以拖动对照历史照片和模型。页面自带中英文切换。[复原手记](CASE_STUDY.md)记录了参考资料、取舍和待改进的地方。

项目开源范围包括制作工具、技能、流程说明和可复现实验。影片、剧照与历史照片各有独立的使用范围。**完整黄鹤楼工程、原始资产、配音和母版没有放入仓库。** 演示程序生成独立的小场景，不会生成整座黄鹤楼。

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
3. **先做小样**。审查贴图、基础网格、修改器、模拟和缺失依赖。只渲染少量代表帧，保留可比的改动前后图。
4. **按帧复验**。看正常速度下的走位，再检查相机峰值。输入变化会产生新的预览目录，损坏的预览帧可以单独补算。

详见 [CLI 操作、资源边界与报告](WORKFLOW.md) 和 [贡献与验证](CONTRIBUTING.md)。在 Windows、Python 3.12 与 Blender 4.5.17 LTS 环境完成了本地验证。其他平台需要实测。

## 开放范围

[GPL-3.0-or-later](LICENSE) 适用于代码与技能，原创说明文档按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享。独立铜球与雨巷小样数据按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 开放。案例影片和剧照保留权利。完整范围与第三方出处见 [NOTICE](NOTICE.md)。
