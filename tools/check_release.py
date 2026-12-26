# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the Git index (including the bytes of staged files), not the private workspace."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = set(
    """
.github/workflows/checks.yml
.gitattributes .gitignore LICENSE requirements.txt AGENTS.md README.md README.en.md
SKILLS.md WORKFLOW.md CASE_STUDY.md CHANGELOG.md CONTRIBUTING.md NOTICE.md
docs/index.html docs/style.css docs/studio.js docs/mark.svg docs/.nojekyll
docs/try.html docs/try.js docs/try.css docs/shot.js docs/install.js
docs/tidepost.html docs/lily.html docs/shorts.js docs/shorts.css
start.py Start-Windows.cmd
.agents/skills/ai-blender-studio/scripts/delivery.py
.agents/skills/ai-blender-studio/scripts/lantern.py
.agents/skills/historical-scene-research/references/exercise.md
tests/test_workflow.py tests/test_release.py tests/smoke_blender.py
tools/check_release.py tools/showcase_sha256.json
.agents/skills/ai-blender-studio/scripts/resources.py
.agents/skills/ai-blender-studio/scripts/studio.py
.agents/skills/ai-blender-studio/scripts/worker.py
.agents/skills/ai-blender-studio/references/production.md
.agents/skills/ai-blender-studio/references/authoring.md
.agents/skills/blender-shot-review/scripts/review.py
.agents/skills/historical-scene-research/references/ledger.md
""".split()
)
for skill in ("ai-blender-studio", "blender-shot-review", "historical-scene-research"):
    for part in ("SKILL.md", "agents/openai.yaml"):
        EXPECTED.add(f".agents/skills/{skill}/{part}")
MEDIA = {
    name + ".webp"
    for name in "copies shared chapters lantern-day lantern-dusk lantern-looks gate hall north river steps street study thomson tower".split()
} | {"wuchang-1871.mp4", "lantern-turn.mp4", "wuchang-360.webm"}
SHORTS = {"tidepost": (55, 93, 115), "lily": (1, 34, 64)}
for film, frames in SHORTS.items():
    MEDIA.update({film + ".mp4", film + "-av1.mp4", film + ".webp"})
    MEDIA.update(f"{film}-{frame:03d}-{side}.webp" for frame in frames for side in ("a", "b"))
EXPECTED.update("docs/media/" + name for name in MEDIA)

PRIVATE = re.compile(
    r"(?i)(?:[a-z]:[/\\]+users[/\\]+|/(?:home|Users)/[^/\s]+/|"
    r"gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{25,}|sk-[A-Za-z0-9_-]{24,}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"(?:(?:api[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"][^'\"]{8,}))"
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def index_blobs():
    paths = {}
    for line in git("ls-files", "--stage", "-z").split(b"\x00"):
        if not line:
            continue
        head, name = line.split(b"\t", 1)
        mode, oid, stage = head.decode("ascii").split()
        name = name.decode("utf-8")
        if mode not in ("100644", "100755") or stage != "0":
            raise ValueError(f"Symlink, unresolved merge, or submodule: {name}")
        paths[name] = oid
    return paths


def check():
    objects = index_blobs()
    if set(objects) != EXPECTED:
        raise ValueError(
            f"Unexpected paths: {sorted(objects.keys()-EXPECTED)}. Missing: {sorted(EXPECTED-objects.keys())}"
        )

    def blob(name):
        return git("cat-file", "blob", objects[name])

    manifest = json.loads(blob("tools/showcase_sha256.json"))
    if set(manifest) != MEDIA:
        raise ValueError("Unexpected media manifest")
    total = 0
    for name in sorted(objects):
        data = blob(name)
        total += len(data)
        if len(data) >= 50 * 1024 * 1024:
            raise ValueError(f"Project file size cap exceeded: {name}")
        if name.startswith("docs/media/"):
            if hashlib.sha256(data).hexdigest() != manifest[Path(name).name]:
                raise ValueError(f"Unreviewed media: {name}")
        elif b"\0" in data or PRIVATE.search(data.decode("utf-8")):
            raise ValueError(f"Check for binary content, local paths or credentials: {name}")
    print(json.dumps(dict(files=len(objects), media=len(MEDIA), total_bytes=total, status="ok")))


if __name__ == "__main__":
    try:
        check()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"blocked: {error}")
