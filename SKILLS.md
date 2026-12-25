# AI Blender Studio · 三个 Codex Skills

**从整套仓库开始**。在 Codex 里打开包含本文件的目录，确保是项目根目录。输入 `$` 搜索技能，或直接输入名字。技能存放在 `.agents/skills`，详见 [Codex 官方技能说明](https://developers.openai.com/codex/skills/)。首次添加后如果当前会话没有列出，请从该项目重新打开会话。

**带到已有项目**。把需要的完整技能文件夹放进目标项目的 `.agents/skills/`，保留目录名、脚本和引用文件。遇到同名目录先比较版本，不能覆盖本地修改。只在一个项目里试用无需安装到用户目录。解压单独的 Skills 包时，确认隐藏目录 `.agents` 也被一起复制。复制分发代码时保留 [GPL 许可](LICENSE)。

## 先选你想做的事

|调用名|需要什么|可以拿到什么|
|---|---|---|
|`$ai-blender-studio`|Python 3.11+、Pillow、psutil、Blender 4.5 LTS|资源预算、可编辑示例、场景报告、小图、轨迹 JSON 与局部补算|
|`$blender-shot-review`|Python 3.11+。PNG 检查另需 Pillow，视频检查另需 ffprobe|缺帧与坏帧区间、相机运动峰值、影片规格与待复看清单|
|`$historical-scene-research`|历史材料、可核对的出处或可用的检索环境|分级台账、未知项、争议和需要验证的观察方向|

三个技能可以分别使用。技能指令为中文，命令与 JSON 字段用英文。技能包只含工具、说明和许可，不含作品媒体。

### 直接粘贴到 Codex

```text
$ai-blender-studio 先检查电脑能否做预览。在 runs 生成两份铜球工程，用同一机位渲染，比较工程大小、网格和画面差异。保留可编辑版本。
```

```text
$blender-shot-review 检查我给的 PNG 序列。预期 000001.png 到 000048.png。列出需补算的帧和需人眼复核的停顿，先不要修改原片。
```

```text
$historical-scene-research 我想根据一张老照片重建街道。请先确认年代与观察方向，区分直接证据、间接推定和艺术补全，把看不见的地方留作待核。
```

## 本地环境

安装 Python 3.11+。需要三维操作时安装 [Blender 4.5 LTS](https://www.blender.org/download/lts/)。只做文字考证可跳过以下命令。

在项目根目录用 PowerShell 创建独立环境。若已经有可用的项目虚拟环境，直接使用对应解释器。

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
& $py $studio doctor
```

若找不到 Blender，可在命令末尾加 `--blender "实际的可执行文件路径"`，或只在当前终端设置 BLENDER_EXE。可选做法是在**自己的可信虚拟环境**根目录保存一行绝对路径至 `blender.txt`。工具优先使用命令行、BLENDER_EXE、PATH，再读取这一项。不要分发虚拟环境或私人路径。Blender 图形界面不必打开。

## 让三个技能接力

1. 用史料技能写一份地标与视角清单。只试脚本可跳过这步。
2. 让制作技能用 `demo` 创建测试项目，再用 `audit runs/demo/shared.blend --track 1 49` 输出相机轨迹。取返回值里的 camera 路径。
3. 把该 JSON 交给审片技能，或执行下列命令。检查峰值附近的画面，再决定是否修改运镜。

```powershell
& $py $studio demo
$report = & $py $studio audit runs/demo/shared.blend --track 1 49 | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$report.camera) { throw "No camera report" }
& $py .agents/skills/blender-shot-review/scripts/review.py --track $report.camera
```

`review` 表示需要复看，`blocked` 表示停止。示例特意包含重复几何与一次略快的横移，适合验证两类提示。项目输出请保留在本地。

**许可**　技能及随附脚本按 GPL-3.0-or-later 分发，本指南按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享，署名 AI Blender Studio。独立程序生成的铜球小样数据按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 开放。
