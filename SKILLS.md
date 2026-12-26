# AI Blender Studio · 说出创意就能开始

先把这句话发到目标项目里的 Codex。

```text
帮我安装这个技能 https://github.com/ch1209498273/ai-blender-studio
```

接下来可以直接说「一艘黄色小潜艇，去珊瑚丛里的邮筒送信」。你不必知道哪个技能负责建模、审片或史料。对方需要能访问 GitHub、执行本机命令、打开渲染图；纯聊天环境可以先提供剧本或脚本，但无法直接在你电脑上渲染。

<a id="install"></a>
## 给执行安装的 AI

1. 以用户打开的目标项目为准，不做全局安装。只在用户已经提出安装时执行。先看当前项目及同一个 Git 仓库内的上级目录有无同名技能。核对已装版本，能沿用的直接读，避免重复安装。上级目录只有部分技能时，按用户授权在原项目补齐或另用独立项目。已有工程的目录与规则保留。
2. 下载[官方 v0.2.1 技能包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)。检查来源、包内路径和可执行脚本；发布页提供摘要时比对。只在新的临时目录解压，不下载影片或整个仓库。不要运行来源不明的场景脚本。
3. 在解压目录运行 `python -B start.py --install "目标项目绝对路径" --guide`。用 Python 3.11+，可直接使用 Blender 4.5 附带的 Python。主程序无法运行时，检查后也可把包内 `.agents/skills` 下三个子目录完整复制到目标项目的同名位置。遇到已修改的同名文件保留并说明，不覆盖、不删项目、不改系统 PATH。
4. 核对以下目录及各自的 SKILL.md、脚本或参考资料。启动器会逐文件核对，重复安装同版会跳过。可选的 `--guide` 仅在空目录或只有 .git 的目录创建项目级 AGENTS.md，让下一次对话知道如何接续。其他目录跳过此文件。只清理本次临时下载和解压产物。
5. 当前对话立即读取安装后的 [创作入口](.agents/skills/ai-blender-studio/SKILL.md)。目标项目内运行 `python -B .agents/skills/ai-blender-studio/scripts/studio.py doctor` 检查 Blender 和资源。安装成功、可渲染、已经看过图是三件不同的事。不在安装阶段默认启动演示或要求新手填写技术参数。
6. 用户只要求安装时，直接说明装到了哪个项目，是否可以渲染，以及「现在想做什么？」。已有题材就开始创作。若 Codex 的技能列表尚未刷新，直接读本地文件可继续工作。在已有非创作项目的新会话里，必要时说「用 AI Blender Studio 做……」。

如果从旧版升级，先区分已发布的原版与用户修改。核对相应发布包、确认用户要求升级后，把旧技能备份到技能搜索目录以外，再安装新版。发现用户改过的文件，先说明差异，保留原件。不要让新手删掉旧项目或重复安装。

### GitHub 安装器备选

仅有仓库根链接时，官方安装脚本仍需要具体的子目录。AI 可以从这里取得路径，不必询问用户。对应仓库为 `ch1209498273/ai-blender-studio`，版本 `v0.2.1`，目标 `<项目>/.agents/skills`。

|技能目录|负责什么|
|---|---|
|[.agents/skills/ai-blender-studio](.agents/skills/ai-blender-studio/SKILL.md)|原创场景、真实渲染、保存版本、检查并复验|
|[.agents/skills/blender-shot-review](.agents/skills/blender-shot-review/SKILL.md)|镜头、轨迹、缺帧、坏帧、视频交付|
|[.agents/skills/historical-scene-research](.agents/skills/historical-scene-research/SKILL.md)|需要史料时才启用，区分证据和补全|

### 可以直接对 AI 说

- 「在一颗小行星上开一家面包店。先让我看看刚开门时的光线。」
- 「镜头先停一下再靠近，别切镜。重点看转弯会不会晕。」
- 「结构先保留，把气氛改成天亮前。给我同一角度对照。」
- 「检查这个 .blend 里哪些贴图丢了，不修改工程。」
- 「根据我给的旧照片，把看不到的部位单独列出来。」

原创建模由 AI 根据你的题材写专属脚本。工具的 `build` 执行并检查它，`preview` 换机位实渲，`clip` 分批生成短片并报告进度。`deliver` 将样片、静帧和可编辑工程放进项目顶层的本地看片页。保留整个项目文件夹，单独移动 HTML 会使链接失效。AI 必须实际看过画面才能给视觉结论。详见[工作流](https://github.com/ch1209498273/ai-blender-studio/blob/v0.2.1/WORKFLOW.md)。

## 可选的本机体验

尚未使用 Codex 时，可以[在线检查自己的镜头](https://ch1209498273.github.io/ai-blender-studio/try.html)。或解压[技能包](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip)，Windows 双击 `Start-Windows.cmd`。回车跑转弯练习，按 2 或 3 生成黄昏或白天雨巷，按 4 安装技能，按 5 准备史料练习。菜单仅提供固定练习和安装；请把原创想法告诉 AI。

## 本地命令

在解压目录任选一条。审片示例在本机直接运行，无需 Blender，也不用安装额外的 Python 包。

```text
python start.py --example
python start.py --create dusk
python start.py --create day
python start.py --history
```

史料练习在 `runs/history/`。黄昏小样保存在 `runs/lantern-dusk/lantern.blend` 和同目录 `preview.png`，白天版本在 `runs/lantern-day`。相机 JSON 的路径会打印出来，拖入网页或传给本地审片技能。输出有修改时另用 `--out` 指定新目录。启动器不下载依赖，也不登录任何账户。

需要 [Blender 4.5 LTS](https://www.blender.org/download/lts/) 时，工具从 `--blender`、环境变量 BLENDER_EXE、PATH、虚拟环境根目录自己的 `blender.txt`、常见安装位置和 Windows 固定磁盘 Tools 目录中的 4.5 免安装版查找。找不到时可加 `--blender "可执行文件绝对路径"`。无需启动图形界面。

### 按需扩展

对照铜球和检查 PNG 文件夹另需 Pillow。psutil 提供更完整的进程采样，某些平台需要它。核对视频帧数和音轨需 PATH 里有 ffprobe。需要这些功能时可在独立虚拟环境中安装 Python 依赖。

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
& $py $studio doctor
& $py $studio demo
```

`review` 表示需要复看，`blocked` 表示停止。不要公开含私人路径的输出与日志。只复制技能文件夹的项目可以直接运行各自的 scripts，无需根目录启动器。

**许可**　技能与脚本依 [GPL-3.0-or-later](LICENSE) 分发，复制分发时保留许可和源码。本指南按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享，署名 AI Blender Studio。独立示例生成的铜球和雨巷数据按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 开放。技能包不含案例媒体。
