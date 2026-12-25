# AI Blender Studio · 三个 Codex Skills

**想先看结果？** 打开[镜头体检](https://ch1209498273.github.io/ai-blender-studio/try.html)，拖动转速提示线看第 33–43 帧为什么被标记。也可以直接选自己的相机 JSON、PNG 序列或视频，全程在浏览器处理。视频模式支持时长、尺寸和时间标记。转速计算需要相机 JSON。

## 把技能带进项目

**最省事的方式**　去[使用 Skills](https://ch1209498273.github.io/ai-blender-studio/#skills)选任务，点「复制安装并试用指令」，把它发到 Codex 中希望使用技能的项目。第一次只添加当前项目缺少的技能目录。装好后选「已安装」，就能复制一句短指令。

**已经下载 ZIP**　先把整个压缩包解压到单独目录。按以下方式任选一种。

- Windows 双击 `Start-Windows.cmd`，直接回车试查镜头。按 2 或 3 生成雨巷，按 4 后把你的项目文件夹拖到窗口，回车即可装入那个项目。按 5 准备复原练习与可编辑台账。启动菜单需要 Python 3.11+，也会尝试 Windows 默认安装的 Blender 4.5 自带 Python。
- 在 Codex 直接打开解压目录，或把 `.agents/skills` 里的三个文件夹分别复制到项目的同名位置。保留所有子目录。也可用 `python start.py --install "目标项目目录"`，工具遇到内容不同的同名技能会保留原件并停止，不改全局配置。

目标项目里输入 `$` 查找。添加后没看到列表可以重启 Codex，也可以直接说「读 .agents/skills/blender-shot-review/SKILL.md，运行内置相机练习」。参见 [Codex Skills](https://developers.openai.com/codex/skills/)。

## 第一次试什么

|发给 Codex 的话|会得到什么|需要什么|
|---|---|---|
|`$ai-blender-studio 生成黄昏雨巷，给我预览和可编辑工程。`|独立的 .blend、实渲图和可检查的相机轨迹|Python 3.11+、Blender 4.5 LTS|
|`$blender-shot-review 试跑内置的转角练习。`|3 秒合成轨迹的峰值和复看区间|Python 3.11+|
|`$historical-scene-research 用随附的黄鹤楼材料做一页复原台账。`|区分三道主檐、上层陈设和楼梯级数的证据|随附文字即可|

已有项目可改成「检查我这份 .blend，先别改动」「找出第 1 到 48 帧中缺失的帧」「根据我给的旧照片判断哪些部位看不见」。有自己的题材时直接说明画面目标与要保留的部分，雨巷仅作独立入门示例。

## 本地命令

在解压目录任选一条。审片示例在本机直接运行，无需 Blender，也不用安装额外的 Python 包。

```text
python start.py --example
python start.py --create dusk
python start.py --create day
python start.py --history
```

史料练习在 `runs/history/`。黄昏小样保存在 `runs/lantern-dusk/lantern.blend` 和同目录 `preview.png`，白天版本在 `runs/lantern-day`。相机 JSON 的路径会打印出来，拖入网页或传给本地审片技能。输出有修改时另用 `--out` 指定新目录。启动器不下载依赖，也不登录任何账户。

需要 [Blender 4.5 LTS](https://www.blender.org/download/lts/) 时，工具从 `--blender`、环境变量 BLENDER_EXE、PATH、虚拟环境根目录自己的 `blender.txt`、常见安装位置查找。找不到时可加 `--blender "可执行文件绝对路径"`。无需启动图形界面。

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
