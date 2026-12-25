# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional end-to-end test. All example data stays inside a fresh temporary folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"
STUDIO = SKILLS / "ai-blender-studio" / "scripts" / "studio.py"
REVIEW = SKILLS / "blender-shot-review" / "scripts" / "review.py"


def command(script, *tokens, blocked=False):
    proc = subprocess.run(
        [sys.executable, "-B", str(script), *map(str, tokens)],
        cwd=ROOT,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONUTF8": "1"},
    )
    if (proc.returncode != 0) != blocked:
        raise RuntimeError(
            f"Unexpected exit {proc.returncode} for {tokens}:\n{proc.stderr}\n{proc.stdout}"
        )
    return json.loads(proc.stdout)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check(root, device):
    def invoke(name, *args):
        return command(STUDIO, name, *args, "--out", root)

    invoke("doctor")
    options = ["--device", device]
    scene = invoke("create", "--look", "dusk", *options)
    require(Path(scene["image"]).is_file(), "No preview beside the editable file")
    track = command(REVIEW, "--track", scene["camera"])
    require(track["camera"]["last"] == 73, "Short camera path missing")
    require(
        invoke("create", "--look", "dusk", *options)["reused"] == [1],
        "Example re-rendered on repeat",
    )
    stats = invoke("demo", *options)
    require(stats["copies"]["status"] == "review", "Duplicate mesh not detected")
    require(stats["shared"]["status"] == "ok", "Unexpected warning for the shared mesh")
    require(stats["comparison"]["unique_faces_saved"] == 9216, "Unexpected demo topology")
    source = Path(stats["shared"]["source"])
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    report = invoke("audit", source, "--track", 1, 49)
    motion = command(REVIEW, "--track", report["camera"])
    require(motion["camera"]["last"] == 49, "Camera samples missing")

    def preview():
        return invoke("preview", source, "--frames", 1, 2, 3, *options)

    first = preview()
    require(first["reused"] == [1] and first["rendered"] == [2, 3], "Existing frame not reused")
    folder = Path(first["folder"])
    require(folder.is_relative_to(root), "Render escaped the temporary folder")
    read = ["--sequence", folder, "--start", 1, "--end", 3]
    require(command(REVIEW, *read)["status"] == "ok", "Example frames did not pass")
    # Deliberately damage only a frame from this temporary run.
    (folder / "000002.png").write_bytes(b"truncated")
    bad = command(REVIEW, *read, blocked=True)
    require(bad["sequence"]["corrupt"] == [[2, 2]], "Broken frame was not isolated")
    repaired = preview()
    require(
        repaired["rendered"] == [2] and repaired["reused"] == [1, 3], "Unexpected re-render scope"
    )
    require(command(REVIEW, *read)["status"] == "ok", "Repair did not pass")
    again = preview()
    require(not again["rendered"] and again["reused"] == [1, 2, 3], "Cache is not stable")
    require(hashlib.sha256(source.read_bytes()).hexdigest() == sha, "The project was changed")
    print(
        json.dumps(
            dict(
                status="ok",
                device=device,
                comparison=stats["comparison"],
                peak=motion["camera"]["peaks"]["speed_m_s"],
                repaired=repaired["rendered"],
                reused=again["reused"],
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--device", choices=["cpu", "optix"], default="cpu")
    args = cli.parse_args()
    base = ROOT / "runs"
    base.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="smoke-", dir=base) as td:
        check(Path(td), args.device)
