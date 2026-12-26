# AI Blender Studio · v0.2.1

**Send the repository link to your AI agent, then describe your shot.** Open a project folder in an agent such as Codex with GitHub access, local execution and image viewing.

```text
Install this skill in my current project https://github.com/ch1209498273/ai-blender-studio
```

```text
Make a tiny mail submarine that delivers a letter to an underwater post box. Give me an editable Blender scene and a short animation.
```

Choose any subject. The agent writes an original Blender scene, inspects real renders from multiple cameras and checks motion. Ask for changes in plain language. Open the local HTML viewing page in the project folder for the movie, poster and editable file. Keep the whole project together. The page uses relative links and creates no extra media copies.

**For the installing agent** · Read [project setup](SKILLS.md#install). On request, extract the [small skills bundle](https://github.com/ch1209498273/ai-blender-studio/releases/download/v0.2.1/ai-blender-studio-skills.zip) to a separate temporary directory, inspect it, then run `python start.py --install "absolute/path/to/project" --guide`. In an empty project this adds an AGENTS.md entry for future sessions. Preserve existing rules and files. Read the installed `.agents/skills/ai-blender-studio/SKILL.md`. Start with the user's own brief. No automatic demo. Requires Blender 4.5 LTS and Python 3.11+ for 3D work. The tools do not contain an AI model.

[Try shot review](https://ch1209498273.github.io/ai-blender-studio/try.html?lang=en) · [Get Codex prompts](https://ch1209498273.github.io/ai-blender-studio/?lang=en#skills) · [Download Skills ZIP](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip) · [Watch the film](https://ch1209498273.github.io/ai-blender-studio/?lang=en) · [中文](README.md) · [Workflow reference](WORKFLOW.md) · [Media and licensing](NOTICE.md)

**Working on your own project?** [Audit a .blend](https://ch1209498273.github.io/ai-blender-studio/?lang=en&task=scene#use) · [Review a shot](https://ch1209498273.github.io/ai-blender-studio/?lang=en&task=shot#use) · [Check historical sources](https://ch1209498273.github.io/ai-blender-studio/?lang=en&task=history#use)

Copy the request and include your path or sources in the Codex message. These links skip the exercise.

[![Yellow Crane Tower above the wall, a 3D interpretation](docs/media/study.webp)](https://ch1209498273.github.io/ai-blender-studio/?lang=en)

## Try a skill before downloading the full repository

Open the [skill picker](https://ch1209498273.github.io/ai-blender-studio/?lang=en#skills). Choose an exercise, select **First use**, copy the request and send it in your Codex project. It adds missing skills under `.agents/skills` in that project and runs one task. If the skill list has not refreshed, reopen Codex or ask it to read the corresponding SKILL.md directly.

Prefer to run it yourself? Extract the [lightweight ZIP](https://github.com/ch1209498273/ai-blender-studio/releases/latest/download/ai-blender-studio-skills.zip) and use Python 3.11+ in the extracted folder. The Windows menu is in Chinese. The commands below work independently of that menu.

```text
python start.py --example
python start.py --create dusk
python start.py --install "path/to/your/project"
```

The first command flags frames 33–43 of a synthetic camera move using Python alone. The second requires Blender 4.5 LTS. Open `runs/lantern-dusk/lantern.blend` or its preview. Use `day` for a daylight version. The third command copies only the skills and preserves local edits. Use `python start.py --history` to make an editable worksheet. No system-wide installation. In a browser, [check a camera track, PNG sequence or local video](https://ch1209498273.github.io/ai-blender-studio/try.html?lang=en) without uploading files. Compare a 0.5 s turn with a 2.75 s turn using two Blender renders of the same path.

|Dusk|Daylight|
|---|---|
|![Dusk](docs/media/lantern-dusk.webp)|![Daylight](docs/media/lantern-day.webp)|

## 1871 · Beneath the Yellow Crane Tower

The camera starts at eye level in a market street in Wuchang, climbs four flights of wooden stairs and moves between two windows overlooking the Yangtze. One continuous shot, 195 seconds, 4,680 frames at 24 fps. This repository includes a [720p web edition with ambient sound](docs/media/wuchang-1871.mp4). Switch to the [360p stream](https://ch1209498273.github.io/ai-blender-studio/?lang=en&lite=1) on slower connections if your browser supports WebM. The 1080p master, original assets and complete Blender project are private.

Visit the [film page](https://ch1209498273.github.io/ai-blender-studio/?lang=en). Choose a chapter, compare the Blender model with John Thomson’s photograph, or try a prompt. The film is a historical interpretation. The flight layout and the count of 84 steps are production choices.

## Use the tools

Open the repository root in Codex. Use `$ai-blender-studio` to build a demo, `$blender-shot-review` to review its camera or an existing movie, and `$historical-scene-research` to separate direct evidence, inference and artistic choices. You can request the response in English.

After installation, copy any one of these requests into your project. For the second one include the path to your camera JSON or numbered PNG files.

```text
$ai-blender-studio Build the dusk lantern alley. Show the real render and editable Blender file. Keep my existing work.
```

```text
$blender-shot-review Use the files I supplied to identify frames for review. Give me frame numbers and reasons. Only report what the files show.
```

```text
$historical-scene-research Use the included tower exercise to classify the evidence for the three eaves, stairs and upper floor furniture.
```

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
