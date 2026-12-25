# AI Blender Studio · v0.1.0

A small, inspectable workflow for AI-assisted Blender production. Three repository-scoped Codex skills cover scene planning and previews, shot review and historical research. The Python tools also run without an AI service.

[中文](README.md) · [Setup](SKILLS.md) · [Workflow reference](WORKFLOW.md) · [Media and licensing](NOTICE.md)

[![Yellow Crane Tower above the wall, a 3D interpretation](docs/media/study.webp)](docs/media/wuchang-1871.mp4)

## 1871 · Beneath the Yellow Crane Tower

The camera starts at eye level in a market street in Wuchang, climbs four flights of wooden stairs and moves between two windows overlooking the Yangtze. One continuous shot, 195 seconds, 4,680 frames at 24 fps. This repository includes a [720p web edition with ambient sound](docs/media/wuchang-1871.mp4). The 1080p master, original assets and complete Blender project are private.

Download the repository and open [docs/index.html](docs/index.html) locally. Switch to English at the top. Choose a chapter, compare the Blender model with John Thomson’s photograph, or try a prompt. The film is a historical interpretation. The flight layout and the count of 84 steps are production choices.

## Use the tools

Open the repository root in Codex. Use `$ai-blender-studio` to build a demo, `$blender-shot-review` to review its camera or an existing movie, and `$historical-scene-research` to separate direct evidence, inference and artistic choices. You can request the response in English.

For a command-line example on Windows, install Python 3.11+ and Blender 4.5 LTS. Put Blender on PATH or set BLENDER_EXE to the executable. From the repository root, run:

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$studio = ".agents/skills/ai-blender-studio/scripts/studio.py"
& $py $studio doctor
& $py $studio demo
& $py $studio audit runs/demo/shared.blend --track 1 49
```

Open the two generated Blender projects and comparison JSON in `runs/demo`. In this example, using one shared mesh for three spheres reduced the stored faces from 13,825 to 4,609 including the floor. Our test files differed in size by 50.48%. This does not predict speed or storage savings in another scene.

To review a movie, install ffprobe on PATH. No Blender installation is needed for this check.

```powershell
& $py .agents/skills/blender-shot-review/scripts/review.py --movie docs/media/wuchang-1871.mp4 --expect-frames 4680 --expect-fps 24 --expect-size 1280 720 --require-audio
```

Only open trusted projects. The preview tool uses a dedicated output directory, CPU by default and, optionally, one monitored OptiX device. It renders up to eight small frames per request. A review flag calls for looking at the result. A blocked check stops the job. The demo reproduces the workflow on an independent scene, not the case film.

Run `& $py -m unittest discover -s tests` for local tests or `& $py tests/smoke_blender.py` for a real Blender round trip. Tested on Windows with Python 3.12 and Blender 4.5.17 LTS.

Code and skill instructions are GPL-3.0-or-later. Original guides are CC BY 4.0. The independent demo data is CC0 1.0. The case film and its renders are shown with rights reserved. See [NOTICE](NOTICE.md) for the complete scope.
