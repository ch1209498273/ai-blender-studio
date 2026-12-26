---
name: ai-blender-studio
description: 在 Blender 中把一句题材做成原创可编辑场景、实际渲染和经复验的短动画。用于从零建模、导演一镜到底、按画面反馈继续修改，以及检查已有 .blend。适合只描述画面、不会编程的创作者。Create or iterate an original Blender scene or short animation from a plain-language brief.
license: GPL-3.0-or-later
---

# AI Blender Studio

创作者说想看什么，你负责让它出现在画面里。只有题材也能开工。已有工程、素材或创作要求优先。对方只问建议时先回答，只要求安装时核对项目里的技能，问一句想做什么就停。不要主动把新题材换成预设示例。

## 接手与执行

- 先看项目约定、上次交付和最近的 `REVIEW.md`。从最新有效工程或脚本接续，确认用户在 Blender 中的手改没有丢失。未指定的灯光、镜头和样片长度先选易于修改的方案，在交付中说清。技术参数不需要新手决定。
- 用一句话描述画面里会发生什么，选一个最能证明它的动作或机位。史实或参考照片会改变构造时，按需用同级 `historical-scene-research`。大型世界和预算参见[制作约定](references/production.md)。
- 下文的 `studio.py` 指本文件旁 `scripts/studio.py` 的绝对路径。在用户项目目录执行，输出放在项目内，不写进技能目录。Python 3.11+。有本地虚拟环境就用它，或使用 Blender 4.5 附带的 Python。先跑 `python studio.py doctor --out runs`。找不到 Blender 先查本机已有安装，命令可加 `--blender PATH`。非默认路径可本次进程设置 BLENDER_EXE。资源不足保留进度，别关用户应用或改全局配置。
- 没有本机执行、文件或读图能力时，说明实际做到哪步。只能提供脚本时不要说已经渲染。没有 Blender 时仍可写好可编辑的场景脚本和说明。
- 如果安装后检查返回 `blocked`，区分版本不兼容和暂时资源不足。后者说明当前可用量、预留量和差额，Windows 提交余量与物理内存分别说明。继续做脚本或审片记录等轻量工作，余量恢复后复检并接着上次有效进度做，不必重新安装。

## 新题材

1. 由你在项目中写这个题材专属的 Blender Python 脚本，例如 `scene.py`。按[原创场景接口](references/authoring.md)构建完整立体模型、材质、布光和镜头。脚本定义 `build()`。它从空场景运行，不要自行保存或渲染。只执行自己为当前任务编写并检查过的可信脚本。
2. `python studio.py build scene.py --out runs` 会另存版本，重开检查并渲染脚本选定的当前帧。动画可用 `--frames 1 24 48` 覆盖实际起点、事件、落点。最多 8 帧。预览默认 CPU，单张可监控 NVIDIA 卡可用 `--device optix`。查看返回的 `source`、`images`、`views` 和 `notes`。
3. 先看图。用下面的检查和复验方式完成迭代。直接生成下一版时沿用同一个脚本文件名，旧版保留。不要停在简报、目录或代码展示阶段。
4. 只有用户点名雨巷或明确想跑内置建模练习时才用 `python studio.py create --look dusk` 或 `day`。只检查相机练习时用 `blender-shot-review`。铜球网格实验 `demo` 另需 Pillow。

## 检查和复验

- **已有工程**。审计可信工程用 `python studio.py audit FILE.blend --out runs`。加 `--track 1 48` 可导出有效帧范围的相机轨迹，单次最多 720 帧。只要求检查时不改原件。外部依赖和历史版本见制作约定。
- **看真实画面**。打开 `images` 里的 PNG。主机位检查轮廓、主体层次、光影、动作接触和四边裁切。选一个侧后方或近景，用 `python studio.py preview FILE.blend --frames 24 --view "机位名"` 验证空间。没有第二机位且确需换角度时，在新版本添加。换角度不会写回原件。
- **看运动**。关键帧成立后才用 `python studio.py clip FILE.blend --frames 1 72`。起止都包含，最多 8 秒、192 帧。沿用相同 `--out` 和设备以复用帧。每批进度写入标准错误，结果 JSON 写入标准输出。运行时告诉创作者实际已完成的帧数。用 Blender 编成无声 MP4，返回 `movie.file` 和 `camera`。需要时用同级 `blender-shot-review/scripts/review.py --track 路径` 分析。按原速复看，有疑点查看前后连续帧。无法播放时检查连续帧并说明限制。未经确认不开长时间全片。
- **修改和再看**。把可见问题定位到帧号或机位。先修影响观感和空间可信度最大的，再以同机位、同帧、同设置复验。动作改过要复查前后过渡。保留已经成立的部分。完成后在 `notes` 指向的文件写下所看图片、问题、修正、复验、残留和下一步。确实没有问题就如实记录，不为了迭代次数改图。
- **整理成品**。复验完成后，取最后一次 `clip` 返回的 `report` 路径，执行 `python studio.py deliver REPORT.json --title "片名" --poster 36`。用真实片名和实际帧号，省略封面时取样本中间帧。静帧作品使用 `build` 或 `preview` 的报告。在项目根目录运行，检查 `page` 里的链接。页面引用本地文件，不移动原件。工程不在当前项目时，直接给原件和画面路径。
- **交给创作者**。先展示实际画面或视频，再给看片页、可编辑工程和一两句观察。使用相对链接的看片页需要连同工程目录保留。区分样片、正式渲染和仍待验证内容。涉及重大风格、路线或史实推定取舍，再让用户根据画面选择。

技术状态 `blocked` 先读报告和同名日志修复。资源异常按保留余量分批，不盲目降质。状态 `review` 需看实际影响，重复网格先看 UV、材质和变形。状态 `ok` 只覆盖技术项，`visual_review: pending` 必须由看过实际输出的人或 AI 复核。重新运行同一预览或短片只补算缺失和校验失败的帧。使用和分发代码须保留 GPL-3.0-or-later 及其许可证。
