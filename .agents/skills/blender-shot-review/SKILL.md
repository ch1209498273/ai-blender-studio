---
name: blender-shot-review
description: 试跑内置相机急转示例，审看 Blender 一镜到底、走位预览、PNG 序列和成片，检查缺帧、破损、相邻重复、相机转速与焦距变化，以及交付视频的画幅、帧率和音轨。用户说镜头晕、抖动、需要补帧或需要核验输出时使用。
license: GPL-3.0-or-later
---

# Blender Shot Review

只读检查，定位到帧号后看真实画面。不要凭数值直接重写相机或启动渲染。

解析本文件旁的 `scripts/review.py` 为绝对路径，以下用 `review.py` 代指。使用 Python 3.11+。按已有输入选择一种或组合多种检查。

用户要求试用、内置练习或只提供本技能名时，运行 `python review.py --example`。无需联网、影片、Blender 或三方库。将同一转弯摊到更长时间可加 `--eased`，用[在线实渲对照](https://ch1209498273.github.io/ai-blender-studio/try.html)观察两条轨迹。用结果里的 fps、first、peaks 和 review_ranges 给出需要复看的帧、时间及原因，明确它是合成示例，随后可换成自己的 JSON、PNG 或视频。有真实输入时直接审查用户文件。只说“检查我的影片”但未提供文件时先找用户指定的输出或询问路径，不能拿示例代替。

- **视频**需要 PATH 中的 ffprobe。用 `python review.py --movie film.mp4` 解码计数。有交付规格才加对应的 `--expect-size 1920 1080 --expect-frames 240 --expect-fps 24 --require-audio`，替换示例数字。时长和平均帧率不能证明恒定帧间隔或音画同步。
- **PNG**需要 Pillow。用 `python review.py --sequence renders --start 1 --end 48 --digits 6`，对应 000001.png 至 000048.png，首尾均含。范围应来自交付计划，不能从现存文件倒推，否则会漏掉首尾缺帧。
- **相机**使用 `python review.py --track camera.json --origin 1`。输入可来自 AI Blender Studio 的 `audit --track`。独立使用时提供形如 `{"fps":24,"units_m":1,"quaternion":"wxyz","frames":[{"frame":1,"position":[0,0,1.6],"rotation":[1,0,0,0],"lens":30},{"frame":2,"position":[0,0.05,1.6],"rotation":[1,0,0,0],"lens":30}]}` 的 JSON。用求值后的世界变换，分段检查在边界重叠至少一帧。origin 是影片首帧。

## 决定如何处理

- 非零退出或 blocked 表示输入或交付问题。列出缺失、破损和规格不符的范围。核实来源、缓存和前一有效帧后再局部补算。
- review 提醒检查相邻重复或运动峰值。范围均含两端，峰值标在后一帧。默认提示线为 20°/秒、2.2 米/秒、6 毫米/秒。按摄影意图调整 `--turn`、`--speed` 和 `--lens`。固定镜头和停留可以重复。别为了消除提示偷偷加速、降采样或删帧。
- 在问题点前后各留两秒，用正常速度看原片，必要时再逐帧。检查视平线、脚底滑步、穿墙、曝光跳变、焦段突变、画面边缘掠过的柱子和声音过渡。只有表格时标为尚未看过。
- 汇报帧号和秒数、现象、影响、建议改动和同段复验。把“通过技术检查”与“观众观看舒适”分开。
