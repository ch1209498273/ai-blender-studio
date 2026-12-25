# 贡献与本地验收

欢迎用一个小型、可复现的例子描述问题。附上 Blender 与 Python 版本、命令、预期、实际现象、问题帧或时间段。如需提供图像，选择有权公开的片段。运行报告和日志可能包含本机目录，先脱敏。

## 检查顺序

1. 依照 [环境准备](SKILLS.md) 建立本地虚拟环境。仓库只包含代码、说明、实验展示和指定的影片网页副本。
2. 在仓库根目录执行 `python -m unittest discover -s tests -v`，覆盖资源边界、输入变化、坏帧、相机峰值、技能和站点文件。
3. 涉及 Blender 时运行 `python tests/smoke_blender.py`。可在有余量且支持 OptiX 的设备上另试 `--device optix`。两项串行。测试只在新建临时目录内生成并损坏一帧，验证局部补算和原工程不变。
4. 打开 `docs/index.html`。也可在本机运行 `python -m http.server 8000 --bind 127.0.0.1 --directory docs`，访问 [本机展示页](http://127.0.0.1:8000/)。逐项检查主片、章节定位、退出即暂停、滑块、语言、技能指令与窄屏排版。访问 `?muted=1` 可静音起播。需要拖动视频时使用支持 HTTP Range 的静态服务或直接打开本地文件。
5. 提交前逐项查看 `git diff --cached --stat` 和 `git diff --cached --check`。在仓库根目录执行 `python tools/check_release.py`，检查 Git 索引里真正会提交的路径、内容和媒体指纹。新增公开素材时须核对许可与出处，按决定更新清单。不要通过关闭检查来消除错误。

项目没有自动上传步骤。离线测试、Git 暂存、提交、远程推送和 Pages 发布是独立动作。

## 打包 Skills

使用本地已核验的提交执行以下命令。压缩包包含三个技能、使用说明、Python 依赖声明和许可，不含案例媒体。输出目录应为空或使用新的版本名。

```powershell
New-Item -ItemType Directory -Force -Path dist | Out-Null
git archive --format=zip --output=dist/ai-blender-studio-skills-v0.1.0.zip HEAD .agents/skills SKILLS.md requirements.txt LICENSE
```

## GitHub Pages

站点入口是 `docs/index.html`，资源均为相对路径，不依赖外部字体或前端构建。计划发布时检查 [GitHub Pages 的发布源设置](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)，从 main 分支的 /docs 构建即可。启用前先确认作品展示范围。
