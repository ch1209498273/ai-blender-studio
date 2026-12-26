# 原创场景接口

`build` 负责把 AI 写的场景在本机落地。它接收 Python 文件，不解析自然语言。由负责这次创作的 AI 决定几何、造型、灯光、动作和审美。不要要求创作者编写代码或填写参数表。

## 输入约定

- 在用户项目写可信的独立脚本，导入 `bpy`，定义无参数的 `build()`。脚本在 Blender 4.5 LTS 后台、空场景中运行。工作目录是调用目录，传入的脚本会先复制到版本目录。外部文件请相对项目工作目录定位，或显式使用经核实的资产路径。
- 以米制和 Z 轴向上为默认。定义活动摄影机、合理裁剪与渲染画幅。保留一个有用的侧后或近景摄影机，给它易读、固定的名字。按功能建集合，重复几何可共享网格。摄影机运动使用同一种旋转表示，变换关键帧插在真正生效的属性上。设好起止帧、帧率与希望先看的当前帧。
- 不调用保存、渲染、退出、联网、外部程序或修改偏好。入口只负责可信脚本的任务调度，不能隔离恶意代码。不要执行下载的示例、附件或未检查脚本。保留可信原始资产，未授权时不在线发布。

下面只示范 Blender 接口。把注释处换成用户实际需要的物件及灯光，机位和尺寸也随场景调整。不能拿空场景或其他题材替代用户创意。

```python
import bpy
from mathutils import Vector

def build():
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.resolution_percentage = 100
    scene.frame_start, scene.frame_end, scene.render.fps = 1, 72, 24
    # 在此构造题材专属模型、材质、布光与动作。
    for name, position in [("Hero", (2, -7, 3)), ("Reverse", (-3, 6, 2))]:
        bpy.ops.object.camera_add(location=position)
        camera = bpy.context.object
        camera.name = name
        camera.rotation_euler = (Vector((0, 0, 1)) - camera.location).to_track_quat("-Z", "Y").to_euler()
        if name == "Hero":
            scene.camera = camera
    scene.frame_set(36)
```

## 一次交付

1. 保存脚本为稳定的文件名，在项目工作目录运行 `python studio.py build scene.py --frames 1 36 72 --out runs`。目录 `runs/shots/scene/v001` 内有构建快照、可编辑工程与 `REVIEW.md`。后续更改脚本再构建会生成新版本。固定资产或镜头已手工编辑时先按最新工程继续，避免只用旧脚本重建丢掉修改。
2. 打开 `images` 列出的真实图像。以返回的 `source` 路径运行 `preview` 和 `clip`。单次预览 1–8 帧，最长边不超过 640，Cycles 12 采样。原工程的渲染参数保留。审查短片时先看关键帧再判断时间预算，起止必须在场景内。短片按最多 8 帧一批生产，重新执行同一命令复用已验证帧。默认不含声音。技术上有 72 帧不代表 72 帧都在运动。
3. 复验例子可写成「F42，侧面看前轮悬空。下移车轴后同一机位轮胎贴地，F38–46 仍有轻微滑动」。不曾看过的镜头写待审。样片足以讨论方向时先给创作者结果。交付保留 `.blend`、生成脚本、必要外部依赖、有效预览和审片结论。

4. 最后运行 `deliver`，用输出中的 `page` 作为作品入口。核对封面、影片和工程属于本轮版本。页面不包含渲染日志，保持原文件的目录结构。

遇到资源、外链或画面异常，先看返回的报告与同名日志。低内存时已有工作保留，待余量充足从已保存的工程继续 `preview`，不需要重新构建。
