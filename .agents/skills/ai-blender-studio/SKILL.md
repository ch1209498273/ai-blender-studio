---
name: ai-blender-studio
description: 为 Blender 4.5 项目规划可复用资产，检查本机资源、场景依赖和性能，实际渲染小样并只补算缺帧。用户要求用 Blender 做三维创作、优化重复网格、建立制作工作流、验收 .blend 或制作预演时使用。无需复制任何案例的工程。
license: GPL-3.0-or-later
---

# AI Blender Studio

把创作要求落实成能打开的工程和能比较的画面。先看现有项目规则、输入、上次确认的画面、帧率与交付范围。只做检查时停在报告。用户只要方案时先回答，不执行改动。

## 找到工具

以本文件所在目录为基准解析 `scripts/studio.py`。下文用 `studio.py` 代指它的**绝对路径**，用 `OUT` 代指用户项目里专用的可写输出目录。不要把产物写进技能目录。命令在目标项目的工作目录执行。优先用项目已有 Python 3.11+ 虚拟环境，需要 Pillow 10.4+ 与 psutil 6+。缺依赖时用局部虚拟环境，避免更改全局安装。使用可信的 Blender 4.5 LTS 可执行文件，默认从 BLENDER_EXE 或 PATH 查找，也可在子命令后给 `--blender PATH`。

## 选择最短路径

1. **先看设备**。执行 `python studio.py doctor --out OUT`。说明剩余资源、当前可用设备和限制。显卡有余量只代表可尝试，用实际预览报告的 devices 核实加速。资源不足先等其他负载结束或缩小试验范围。保留用户应用。
2. **新项目**。先写创作简报，见 [制作约定](references/production.md)。需要目录时用 `python studio.py init --out OUT`。用户只想验证链路时直接运行 `python studio.py demo --out OUT`，比较两份 .blend、两张实渲 PNG 和 `OUT/demo/comparison.json`。第一份刻意包含重复网格，预期 review。已有工程跳过示例。
3. **创作与保存**。按简报用 Blender 生成或修改独立版本，保留资产原件和可回退副本。每次重要保存后执行 `python studio.py audit "scene.blend" --out OUT`。读返回的 report。需要相机轨迹时加 `--track 1 49`，换成场景有效范围，单次最多 720 帧。轨迹 JSON 可交给 `blender-shot-review`。
4. **小样**。选能代表复杂度和构图的实际帧，执行 `python studio.py preview "scene.blend" --frames 1 12 24 --out OUT`。默认 CPU，单块可监控 NVIDIA 卡可试 `--device optix`。每次最多 8 帧，最长边不超过 640 像素，Cycles 12 采样。读 folder 中的图像。重跑相同命令复用已校验帧，输入变化会切换缓存目录。不要擅自转为全片任务。
5. **验收**。从主要机位和侧后方看真实渲染，涉及走位时检查连续画面。一次改一类问题，复测同机位。给用户可打开的结果、实际数据、仍有疑点的地方和需要决定的美术选择。

## 解释状态

- `blocked` 或非零退出时先读对应 JSON 和同名日志，修复错误后再跑。不得绕过资源保护。
- `review` 要结合画面。比较上次与本次的 growth，检查材质、UV、形变、缓存和贴图用途，再决定是否共享或分区。不要为消除提示自动删资源。
- `ok` 仅覆盖该检查范围。基础网格不计修改器求值和实例展开，显存为全机采样，外部序列、烘焙和节点动态路径需手工核实。只处理可信 .blend，禁用自动执行不能替代安全隔离。

使用和分发本技能代码须保留 GPL-3.0-or-later 及其许可证。
