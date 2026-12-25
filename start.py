# SPDX-License-Identifier: GPL-3.0-or-later
"""Local launcher. No network, account or changes to a global skills directory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
SKILLS = BASE / ".agents" / "skills"
NAMES = ("ai-blender-studio", "blender-shot-review", "historical-scene-research")
STUDIO = SKILLS / NAMES[0] / "scripts" / "studio.py"
REVIEW = SKILLS / NAMES[1] / "scripts" / "review.py"


def run(script, *args):
    command = [
        sys.executable,
        "-B",
        *(["-S"] if sys.flags.no_site else []),
        str(script),
        *map(str, args),
    ]
    proc = subprocess.run(
        command,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    if proc.returncode:
        raise ValueError((proc.stderr or proc.stdout).strip())
    return json.loads(proc.stdout)


def install(project):
    project = Path(project).expanduser().resolve(strict=True)
    if not project.is_dir() or project in {Path.home(), Path(project.anchor)}:
        raise ValueError("请选择已经存在的项目文件夹，不能选择主目录或磁盘根目录。")
    folder = project / ".agents" / "skills"
    for path in [folder.parent, folder]:
        if path.is_symlink() or path.resolve() != path or (path.exists() and not path.is_dir()):
            raise ValueError("目标目录经过链接或被占用，请换一个项目目录。")
    result = {"installed": [], "unchanged": []}
    pending = []
    for name in NAMES:
        src, dest = SKILLS / name, folder / name
        files = [
            p
            for p in src.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
        ]
        if (
            src.is_symlink()
            or any(p.is_symlink() for p in src.rglob("*"))
            or src / "SKILL.md" not in files
        ):
            raise ValueError(f"技能文件不完整或经过链接，请重新解压 {name}")
        if dest.is_symlink() or dest.resolve() != dest:
            raise ValueError(f"请检查技能目录链接 {dest}")
        if dest.exists():
            if any(p.is_symlink() for p in dest.rglob("*")) or not all(
                (dest / p.relative_to(src)).is_file()
                and (dest / p.relative_to(src)).read_bytes() == p.read_bytes()
                for p in files
            ):
                raise ValueError(f"已有不同内容，已保留原文件，请使用新的项目文件夹。{dest}")
            result["unchanged"].append(name)
        else:
            pending.append((src, dest))
    for src, dest in pending:
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        result["installed"].append(src.name)
    return result


def exercise():
    result = run(REVIEW, "--example")
    camera = result["camera"]
    peak = camera["peaks"]["turn_deg_s"]
    a, b = camera["review_ranges"]["turn_deg_s"][0]
    print("内置练习 · 3 秒合成轨迹 · 24 fps")
    print(f"建议复看第 {a}–{b} 帧，转速峰值在第 {peak['frame']} 帧，达到 {peak['value']:.2f}°/秒。")
    sec = lambda n: (n - camera["origin"]) / camera["fps"]
    print(f"提示线 {camera['limits']['turn_deg_s']:g}°/秒 · 约 {sec(a):.2f}–{sec(b):.2f} 秒")
    smooth = run(REVIEW, "--example", "--eased")["camera"]["peaks"]["turn_deg_s"]
    print(f"同样转过 24°，从 0.5 秒放宽到 2.75 秒，峰值降至 {smooth['value']:.2f}°/秒。")
    print("这是合成示例。可以打开下方网页，对照两次转弯的画面。")
    print("https://ch1209498273.github.io/ai-blender-studio/try.html")


def history(out):
    refs = SKILLS / NAMES[2] / "references"
    root = Path(out).resolve() / "history"
    root.mkdir(parents=True, exist_ok=True)
    sources = (refs / "exercise.md").read_text(encoding="utf-8")
    template = (refs / "ledger.md").read_text(encoding="utf-8")
    for name, text in (("exercise.md", sources), ("ledger.md", template)):
        dest = root / name
        if not dest.exists() and not dest.is_symlink():
            with dest.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
        elif dest.is_symlink() or not dest.is_file() or dest.read_bytes() != text.encode("utf-8"):
            print("保留已有文件", dest)
    print("黄鹤楼复原练习 · 先判断三道主檐，再分清供龛的位置和木梯的级数。")
    print("阅读材料", root / "exercise.md")
    print("可编辑台账", root / "ledger.md")
    print("交给 Codex：用 $historical-scene-research 读这些提要，填好一页台账，标明待核之处。")


def create(look, out, blender):
    print("正在检查设备并创建雨巷灯笼，请稍候。", flush=True)
    extra = ["--blender", blender] if blender else []
    report = run(STUDIO, "create", "--look", look, "--out", out, *extra)
    print(
        "可编辑工程", report["source"], "\n预览图", report["image"], "\n相机轨迹", report["camera"]
    )
    if report["status"] == "review":
        print("需要复看", report["warnings"], report["growth"])
    print("复查报告", report["report"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--install", metavar="PROJECT", help="Copy the three skills into an existing project"
    )
    mode.add_argument("--example", action="store_true", help="Try a motion check without Blender")
    mode.add_argument("--history", action="store_true", help="Prepare an editable history exercise")
    mode.add_argument("--create", choices=("day", "dusk"), help="Render the lantern alley")
    parser.add_argument("--out", default="runs")
    parser.add_argument("--blender", help="Path to Blender 4.5 LTS")
    args = parser.parse_args(argv)
    if not any([args.install, args.example, args.create, args.history]):
        print("\nAI Blender Studio  |  1  立即试一次镜头检查（无需 Blender）")
        print("                       2  生成黄昏雨巷 + .blend")
        print("                       3  生成白天雨巷 + .blend")
        print("                       4  把三个技能装到现有 Codex 项目")
        print("                       5  准备黄鹤楼史料练习和台账模板")
        choice = input("请输入 1–5，直接回车试用镜头检查 > ").strip() or "1"
        if choice == "4":
            args.install = input("粘贴或拖入项目文件夹路径 > ").strip().strip('"')
            if not args.install:
                raise ValueError("未指定项目，没有安装。")
        elif choice in {"2", "3"}:
            args.create = "dusk" if choice == "2" else "day"
        elif choice == "5":
            args.history = True
        elif choice != "1":
            raise ValueError("未选择有效操作，没有修改文件。")
    if args.install:
        result = install(args.install)
        print(
            f"安装了 {len(result['installed'])} 个技能，已有 {len(result['unchanged'])} 个相同版本。"
        )
        print("在 Codex 打开该项目，输入 $blender-shot-review 帮我检查内置示例。")
    elif args.history:
        history(args.out)
    elif args.create:
        if not args.blender:
            sys.path.insert(0, str(STUDIO.parent))
            from resources import blender_path

            try:
                blender_path()
            except ValueError:
                if not sys.stdin.isatty():
                    raise
                args.blender = (
                    input("没有找到 Blender 4.5。拖入 blender.exe，或直接回车退出 > ")
                    .strip()
                    .strip('"')
                )
                if not args.blender:
                    return
        create(args.create, args.out, args.blender)
    else:
        exercise()


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, EOFError) as exc:
        sys.exit(f"未完成 · {exc}")
