# 贡献与本地验收

欢迎用一个小型、可复现的例子描述问题。附上 Blender 与 Python 版本、命令、预期、实际现象、问题帧或时间段。如需提供图像，选择有权公开的片段。运行报告和日志可能包含本机目录，先脱敏。

## 检查顺序

1. 依照 [环境准备](SKILLS.md) 建立本地虚拟环境。仓库只包含代码、说明、实验展示和指定的影片网页副本。
2. 在仓库根目录执行 `python -m unittest discover -s tests -v`，覆盖资源边界、输入变化、坏帧、相机峰值、技能和站点文件。
3. 涉及 Blender 时运行 `python tests/smoke_blender.py`。可在有余量且支持 OptiX 的设备上另试 `--device optix`。两项串行。测试在独立临时目录构建两版原创动画、切换机位、验证相机告警和无声 MP4。分别损坏两组测试序列中的一帧，验证局部补算和原件不变。
4. 打开 `docs/index.html`。也可在本机运行 `python -m http.server 8000 --bind 127.0.0.1 --directory docs`，访问 [本机展示页](http://127.0.0.1:8000/)。逐项检查主片、章节定位、退出即暂停、滑块、语言、技能指令与窄屏排版。打开 `docs/try.html`，核验提示线、JSON、缺失或损坏的 PNG 与本地视频标记。访问 `?muted=1` 可静音起播。需要拖动视频时使用支持 HTTP Range 的静态服务或直接打开本地文件。
5. 从首页的「AI 短片」进入两部案例。播放完整片段，检查播放互斥、创意复制、三组修改对照和细节标记。用「看成片这一帧」核对帧号和主机位，再返回对应组。检查中英文桌面和窄屏入口。只使用批准展示的影片与实渲图片，检查文件元数据，原始工程、场景脚本和工作记录留在本地。
6. 提交前逐项查看 `git diff --cached --stat` 和 `git diff --cached --check`。在仓库根目录执行 `python tools/check_release.py`，检查 Git 索引里真正会提交的路径、内容和媒体指纹。新增公开素材时须核对许可与出处，按决定更新清单。不要通过关闭检查来消除错误。

提交到 main 或向 main 提交合并请求时，GitHub 会复查文件清单、媒体指纹、轻量示例、浏览器脚本和单元测试。仓库检查仅需读取权限。实际 Blender 渲染、屏幕审看和打包仍在本地完成。Pages 从 main 的 /docs 自动发布。

## 打包 Skills

使用本地已核验的标签执行以下命令。压缩包包含三个技能、使用说明、启动器、Python 依赖声明和许可，不含案例媒体。输出目录应为空或使用新的版本名。

```powershell
New-Item -ItemType Directory -Force -Path dist | Out-Null
git archive --format=zip --output=dist/ai-blender-studio-skills.zip v0.2.1 .agents/skills SKILLS.md requirements.txt LICENSE start.py Start-Windows.cmd
```

## GitHub Pages

站点入口是 `docs/index.html`，资源均为相对路径，不依赖外部字体或前端构建。发布时核对 [GitHub Pages 的发布源设置](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)，本项目从 main 分支的 /docs 构建。发版时保持 Release 的技能包文件名稳定，更新首页、README 和 install.js 里的固定版本链接，从公开链接重新下载，解压试用。
