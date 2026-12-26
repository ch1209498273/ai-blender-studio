# 从创意到复验

把审美选择保留给创作者。自动化负责给出可核验的证据，像“要不要保留老街开场”“是否进入塔楼”这样的决定应交给人。

## 原创场景从哪里开始

创作者只需要发送[仓库地址](https://github.com/ch1209498273/ai-blender-studio)请 AI 安装，然后描述画面。AI 根据题材写好 `scene.py` 中的 `build()`。这份文件由 AI 为当前创作编写，按[原创场景接口](.agents/skills/ai-blender-studio/references/authoring.md)实现，内容不会固定为某个示例。

以已编写的 72 帧、24 fps 场景为例。以下命令供执行者使用，路径与机位名以实际返回为准。

```powershell
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
python $studio doctor
$take = python $studio build scene.py --frames 1 36 72 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$take.source) { throw "Review the build report" }
python $studio preview $take.source --view Reverse --frames 36
```

实际查看这些图片，先解决空间、遮挡和主体辨认问题。通过后运行 `python $studio clip $take.source --frames 1 72`。若帧序有问题，找到第一个问题帧，改脚本后用相同文件名再次构建。同一个 `--out` 下的 `shots/scene/v001`、`v002` 各有自己的工程、脚本快照和复验记录。工程被手工编辑过，应基于现有工程另存，保护手工修改。历史版本不会自动删除。

## 可运行入口

先完成 [Skills 环境准备](SKILLS.md)。以下例子在项目根目录运行。

```powershell
$py = ".\.venv\Scripts\python.exe"
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
$review = ".agents/skills/blender-shot-review/scripts/review.py"
& $py $studio init --out runs
& $py $studio doctor
& $py $studio create --look dusk
& $py $review --example
& $py $review --example --eased
& $py $studio demo
& $py $studio audit runs/demo/shared.blend --track 1 49
& $py $studio preview runs/demo/shared.blend --frames 1 2 3
& $py $review --movie docs/media/wuchang-1871.mp4 --expect-size 1280 720 --expect-fps 24 --expect-frames 4680 --require-audio
```

运行已编写的脚本或内置练习无需 API 密钥。短片由 Blender 编码并重新载入，独立影片的完整解码检查另需 [ffprobe](https://ffmpeg.org/ffprobe.html)。图像和轨迹审查无需 ffprobe。代码没有联网上传、自动部署或远程任务。

|命令|作用|输出和边界|
|---|---|---|
|`init`|创建一套项目目录|原始素材、模型、材质、动画、灯光、镜头、空间分区、声音、后期、缓存和报告分开。现有文件保持原样|
|`doctor`|读取 Blender 版本、内存、磁盘和显卡信息|资源容量用 MiB。系统线程与分配线程分开。仅监测单张可用的 NVIDIA 卡。不可监控时返回空值|
|`build`|执行校核过的本地原创脚本|清空独立工作进程中的默认场景，运行传入脚本的 build()，保存到新目录、重开、审计和实渲。默认使用已选当前帧。此选项会执行 Python，仅传入可信脚本。|
|`clip`|以主机位生成短动画样片|起止均含，非负帧，最多 8 秒、192 帧，按最多 8 帧分批，使用相同帧缓存。校验后用 Blender 合成无声 H.264 MP4。轨迹交给审片技能，连续画面由 AI 查看。|
|`create`|用 `--look dusk` 或 `--look day` 生成灯笼雨巷，实渲一帧并提取轨迹|打开 `runs/lantern-dusk` 或 `runs/lantern-day`。`camera` 是 73 个采样点的轨迹，可交给审片技能。工程被修改后另选新目录。|
|`demo`|生成并重开独立网格与共享网格两个示例，实渲第 1 帧|在 `runs/demo` 下生成工程、生成记录与 comparison.json。改过示例请换一个 `--out`|
|`audit`|只读检查一个可信工程的活动场景|对象、面数、共享关系、重复候选、材质、图片尺寸、模拟、修改器、依赖、加载和进程采样。可加 `--track 起帧 尾帧` 输出连续相机数据|
|`deliver`|基于已有报告生成本地看片页|在项目根目录执行。报告、工程和预览均须位于项目内。无需再启动 Blender。|
|`preview`|先检查再预览|每次最多 8 帧，长边不超过 640，Cycles 12 采样，8 位 RGB PNG。默认 CPU。可加 --view 指定另一个机位，缓存分开，不写回原工程|
|`review.py`|分析 PNG、相机或影片|输入可组合。错误退出非零，提醒和通过均为零，区分 JSON 的 status|

## 同一路径，不同的转弯

[打开练习对照](https://ch1209498273.github.io/ai-blender-studio/try.html)。摄影机以每秒 0.8 米前进，转过 24°。用相同的平滑插值，将转弯从 0.5 秒延长到 2.75 秒，实测轨迹峰值从 71.83°/秒降为 13.09°/秒。拖动提示线只会改变标记范围。选择急转或缓转才会切换轨迹和实渲画面。

曲线有 73 个采样点，包含第 3 秒的结束边界。两段动画在独立的雨巷场景里按相同轨迹渲染，各 72 帧、24 fps。为让切换时保持同一时刻，两版在一个静音视频中并排保存。启动器中的 `--example` 打印两组峰值，审片脚本使用 `--example --eased` 可单独查看缓转数据。

## 在项目最外层交付

从项目根目录执行。示例采用活动机位、CPU 和 72 帧场景。沿用之前预览时的设备和输出目录。进度写入标准错误，标准输出保留 JSON。若相同命令中断，修复问题后重试。

```powershell
$clip = python $studio clip $take.source --frames 1 72 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$clip.movie) { throw "Clip failed" }
python $studio deliver $clip.report --title "我的第一部短片" --poster 36
```

如果已经存在短片，请直接使用相应的报告文件，无需重复渲染。只做静帧时使用 `$take.report`。选用已预览的帧作封面，省略时取样本中间帧。工具核对工程、封面和影片的校验值，在项目最外层写入「观看 · 片名.html」。可在本机浏览器打开。页面使用相对链接，不复制工程或影片。整个项目移走时页面仍可用。传输项目时请另行核对外链资产。已有页面保持原样，同内容复用，内容不同则另取名字。

## 报告和复用

每次 build、audit、preview 或 clip 在 `runs/reports` 留下带时间的 JSON 和日志。source 指向输入，report 指向本次报告，folder 指向预览目录。成功的任务会尝试压缩超过或等于 1 MiB 的日志，核验解压内容一致且更小后保留 .log.gz。报告的 log 字段给出路径。失败时保留原始日志。日志含本地绝对路径，别直接放进公开问题单。检查按相同工程路径、相同机位、模式和设备寻找上次有效报告。指标增幅超过 25% 且超过该项最小变化量时记录 growth。

```powershell
$shot = & $py $studio preview runs/demo/shared.blend --frames 1 2 3 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$shot.folder) { throw "Preview failed" }
& $py $review --sequence $shot.folder --start 1 --end 3
```

改动帧范围时，重复执行 preview 只补算缺失、损坏或校验值不匹配的帧。输入工程、可识别依赖、工具源码、Blender 版本或设备标识变化会切换预览缓存。脚本不会推断跨版本的最小受影响区间。改了分区就复查它的装配镜头，连续模拟要从前一有效烘焙起点重算。只改声音或字幕优先重新合成。

外部序列、几何节点动态路径、缓存要手工补全。例如在 `scene.blend` 旁写 `scene.deps.json`，内容为 `["../cache/001.abc", "../cache/002.abc"]`。每项是相对 .blend 的单个文件名。清单存在不代表烘焙或引用一定正确。

## 资源策略与适用范围

- 同一系统临时目录下，制作脚本同时只运行一个 Blender 任务，线程上限 8。预留可用内存 6 GiB、输出盘 50 GiB、系统盘 10 GiB，Windows 另留 2 GiB 提交余量，监测 OptiX 任务时显存留 1.5 GiB。单次后台任务设置 10 分钟保护。没有自动启动全片正式渲染的入口。
- 新场景预览先按至少 2 GiB 估算。复用相同输入的成功样本时，按峰值加余量重新估算，同时考虑场景体积、纹理和几何。新建版本与前一次有效实测版本对照。分批过程中报告显示 `rendering`。作业意外中止后，核对进程是否已退出，继续原命令可复用已核验的帧。
- 文件大小、纹理和基础三角面数只用于初估。程序定期采样资源，短时峰值可能遗漏。GPU 用量是整卡采样，不能当作单个 Blender 进程的独占数据。确认加速请看实际 preview.devices。
- 工程审查以基础网格为准。嵌套集合、修改器求值、毛发与复杂节点的真实开销需用代表帧验证。重复候选只比较几何和拓扑，合并前另查 UV、绑定、材质、形态键与动画。程序不自动合并资产。
- 只打开可信工程。后台使用工厂启动并禁用自动脚本，不会替代安全隔离。文件输出合成节点会拦截预览。预览取三维活动相机，跳过视频序列编辑器。
- 相机轨迹记录位置、世界旋转与焦距。单次最多 720 帧，长镜头分段并重叠一帧。角速度包含俯仰与滚转。线速度门槛与焦段变化用于提示，不能替代观看。PNG 检查适用普通 8 位渲染序列，视频计帧不判断是否有剪切、黑帧或口型偏差。

## 每轮如何交付

先确定分辨率、时间范围、使用的工程版本与相机。给出可以打开的图片、片段和可编辑源文件，附具体问题帧与复验。对比性能时给出相同输入、设置和可见差异。未经确认不启用长时间高质量整片渲染。
