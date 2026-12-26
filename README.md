# AI Blender Studio · v0.2.1

**把链接发给 AI，再说你想拍什么。** 你定创意。AI 在 Blender 里建模、布光、做动画，打开实渲检查，修改后用同一镜头复验。工程和每版脚本都留在你手里。

[看两部短片与 AI 自审](https://ch1209498273.github.io/ai-blender-studio/#shorts)　·　[看《1871：黄鹤楼下》](https://ch1209498273.github.io/ai-blender-studio/)　·　[在线试审镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)　·　[技能包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)　·　[English](README.en.md)

## 第一句，安装

让能读 GitHub、操作本机文件和运行 Blender 的 AI 打开你的创作文件夹，例如在 Codex 里新建一个空项目。发送这一句。

```text
帮我在当前项目安装这个技能 https://github.com/ch1209498273/ai-blender-studio
```

**给负责安装的 AI**　这是三个协作技能。用户要求安装时，先读[安装步骤](SKILLS.md#install)。把[轻量发布包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)解压至项目外的临时目录，核对文件并检查安装脚本，再运行 `python start.py --install "目标项目绝对路径" --guide`。只在空项目补一个创作入口，已有指令和文件保留。读取装好的 `.agents/skills/ai-blender-studio/SKILL.md`，确认可用后让用户直接描述想法。若用户已经给了题材就接着创作。不要默认跑雨巷或要求用户点菜单。

## 第二句，说你想拍什么

```text
我想做一艘在海底送信的小潜艇，给我能改的工程和一小段动画。
```

题材随你换。只要静帧，也可以说「我想看到月面温室刚刚开花的样子」。有了画面，接着说「让信投进去以后再亮灯」就可以继续。

1. AI 根据你的要求写这次创作专用的场景脚本，实际生成可编辑的 `.blend` 和关键帧。
2. 检查主镜头、侧面或细节，动画另看连续帧。把问题记到具体机位和帧号。
3. 修正后再渲。打开项目最外层的「观看 · 片名.html」，就能看样片、找静帧和可编辑工程。保留整个项目文件夹，页面引用其中的文件。做长片时先看小样，确认再扩大。

需要本机执行能力、Blender 4.5 LTS 和 Python 3.11+（可用 Blender 自带的 Python）。画面自审需要能看图的 AI。工具本身不含大模型。只用网页可以[试审自己的镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)，文件在浏览器内处理。不会自动上传创作。

**已有项目**　[检查我的 .blend](https://ch1209498273.github.io/ai-blender-studio/?task=scene#use)　·　[审看我的镜头](https://ch1209498273.github.io/ai-blender-studio/?task=shot#use)　·　[整理我的史料](https://ch1209498273.github.io/ai-blender-studio/?task=history#use)

## AI 怎样把一句话拍成短片？

两次模拟新用户试用，各从一句创意出发。AI 编写 Blender 场景，打开实渲自审，找到问题后修改并复验。点海报直接看片，展开下方手记能看到修改前后的同一帧。

|[深海邮局 · 7 秒 · 后期拟音](https://ch1209498273.github.io/ai-blender-studio/tidepost.html)|[睡莲灯 · 3 秒 · 无声](https://ch1209498273.github.io/ai-blender-studio/lily.html)|
|---|---|
|[![深海邮局](docs/media/tidepost.webp)](https://ch1209498273.github.io/ai-blender-studio/tidepost.html)|[![睡莲灯](docs/media/lily.webp)](https://ch1209498273.github.io/ai-blender-studio/lily.html)|
|「我想做一艘在海底送信的小潜艇。」|「我想看一盏暖橘色的小纸灯从白色睡莲里慢慢升起来。」|

<details>
<summary>《深海邮局》的创意和三组修改对照</summary>

> 我想做一艘在海底送信的小潜艇，给我能改的工程和一小段动画。

AI 让一条小鱼驾驶黄铜潜艇，用机械臂把信送进红邮筒。观众怎么知道信送到了？让邮筒亮一下灯。

**[信封去哪儿了？](https://ch1209498273.github.io/ai-blender-studio/tidepost.html#mist)**　F055 · 主镜头 · 调整构图

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 潜艇与红邮筒之间的信封](docs/media/tidepost-055-a.webp)|![修改后 · 潜艇与红邮筒之间的信封](docs/media/tidepost-055-b.webp)|
|水雾泛白，信封右沿和邮筒叠在一起。远看很难认出潜艇正送什么。|减轻雾气，修正相机旋转，把信封放在深色水面前。红蜡封和投口都看清了。|

**[多出来的一截金属杆](https://ch1209498273.github.io/ai-blender-studio/tidepost.html#arm)**　F093 · 投口检查机位 · 非成片视角

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 投口前的金属杆、夹爪和蜡封](docs/media/tidepost-093-a.webp)|![修改后 · 投口前的金属杆、夹爪和蜡封](docs/media/tidepost-093-b.webp)|
|换到投口前，能看到金属杆越过夹爪，斜穿到蜡封旁边。主镜头里很难发现。|让套筒按两端关节的距离伸缩。再看第 93 帧，杆头停在夹爪处，信面露了出来。|

**[等信落下，再亮灯](https://ch1209498273.github.io/ai-blender-studio/tidepost.html#signal)**　F115 · 主镜头 · 动作时序

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 邮筒顶灯和投口](docs/media/tidepost-115-a.webp)|![修改后 · 邮筒顶灯和投口](docs/media/tidepost-115-b.webp)|
|信还在投口，顶灯已经亮了。送达的信号抢在动作前面。|先松爪、再落信。第 115 帧灯还暗着，第 122 帧信尾消失，第 136 帧再看，灯已经亮了。|

AI 连看第 67–138 帧，核对翻转、松爪、落信和亮灯的顺序，再按正常速度看完 168 帧。主镜头里的夹爪仍然很小，投口特写只用来检查。 这部试片伴随工具开发完成。水声、气泡和机械声为后期单独制作的拟音。

[播放《深海邮局》并定位到关键帧](https://ch1209498273.github.io/ai-blender-studio/tidepost.html) · [MP4](docs/media/tidepost.mp4)

</details>

<details>
<summary>《睡莲灯》的创意和三组修改对照</summary>

> 我想看一盏暖橘色的小纸灯从白色睡莲里慢慢升起来，能照亮夜里的湖面，带点童话感。给我能接着改的工程和一小段能播放的动画。

AI 把镜头放在水面附近。灯穗离开花心时，金色倒影随着波纹铺开，最后让纸灯在半空停一停。

**[把星纹从白光里找回来](https://ch1209498273.github.io/ai-blender-studio/lily.html#paper)**　F001 · 主镜头 · 第 1 版和第 4 版

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 花心的纸灯与月光下的叶片](docs/media/lily-001-a.webp)|![修改后 · 花心的纸灯与月光下的叶片](docs/media/lily-001-b.webp)|
|灯纸亮得发白，星纹几乎融进灯罩。右边几片睡莲叶泛着大片冷光，比花心还抢眼。|降低灯纸的漫反射和月光强度，让叶面更粗糙。再看花心，白色星纹从暖橘色的灯纸上显出来了。|

**[让倒影跟着水波走](https://ch1209498273.github.io/ai-blender-studio/lily.html#water)**　F034 · 主镜头 · 第 2 版和第 4 版

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 睡莲下方的金色倒影](docs/media/lily-034-a.webp)|![修改后 · 睡莲下方的金色倒影](docs/media/lily-034-b.webp)|
|灯已经升起来，水面只剩几道窄窄的金线。画面上方两角还露出了湖面的边界。|拓宽湖面，让暖光和水波共用纹理，随灯的位置改变亮度。花瓣下方现在有了连成一片的暖色。|

**[换个角度，提梁出画了](https://ch1209498273.github.io/ai-blender-studio/lily.html#handle)**　F064 · 侧面检查机位 · 第 3 版和第 4 版

|修改前 · AI 自审|修改后 · 复验|
|---|---|
|![修改前 · 侧面观察灯的提梁与上方留白](docs/media/lily-064-a.webp)|![修改后 · 侧面观察灯的提梁与上方留白](docs/media/lily-064-b.webp)|
|主镜头里纸灯始终完整。换到侧面检查灯穗时，发现纸灯升到高处，提梁被画面上缘切掉了。|拉远侧机位，调整俯角和焦距，再查第 1、17、34、64 帧。提梁完整，灯穗经过花瓣时也看得清了。|

AI 连看第 27–42 帧，检查灯穗离开花心的瞬间，再复看完整的 72 帧。成片沿用主镜头，侧机位只用来检查。前景倒影为这个角度做了艺术补光。 这次试用从空文件夹和公开的 v0.2.0 安装包开始，保留了四版可编辑工程。

[播放《睡莲灯》并定位到关键帧](https://ch1209498273.github.io/ai-blender-studio/lily.html) · [MP4](docs/media/lily.mp4)

</details>

两段短片均为 640 × 360、24 fps，分镜和美术选择由 AI 补全。公开内容包括成片、精选渲染图和制作手记。工程和源素材留在本地。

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
