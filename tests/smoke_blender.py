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
    if tokens[0] == "clip" and not blocked:
        if "frames verified" not in proc.stderr or "verifying MP4" not in proc.stderr:
            raise RuntimeError("Missing batch progress")
    return json.loads(proc.stdout)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


TINY_SCENE = '''"""A standalone animated prop. No example scene or external asset."""
import bpy
from mathutils import Vector


def build():
    s = bpy.context.scene
    assert not s.objects
    s.render.resolution_x, s.render.resolution_y = 192, 108
    s.render.resolution_percentage = 100
    s.frame_end, s.render.fps = 12, 24
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2)
    prop = bpy.context.object
    for frame, x in [(1, -1.5), (12, 1.5)]:
        prop.location.x = x
        prop.keyframe_insert(data_path="location", frame=frame)
    bpy.ops.object.light_add(type="AREA", location=(0, -3, 3))
    bpy.context.object.data.energy = 400
    for name, loc in [("Main", (0, -9, 0)), ("Reverse", (4, 6, 4))]:
        bpy.ops.object.camera_add(location=loc)
        cam = bpy.context.object
        cam.name = name
        cam.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        if name == "Main":
            s.camera = cam
            s.timeline_markers.new("start", frame=1).camera = cam
            for f in (1, 12):
                cam.keyframe_insert(data_path="rotation_euler", frame=f)
            cam.rotation_mode = "QUATERNION"
    s.frame_set(3)
'''


def check_authored_scene(invoke, root, options):
    script = root / "new idea.py"
    script.write_text(TINY_SCENE, encoding="utf-8")
    first = invoke("build", script, *options)
    require(first["rendered"] == [3], "Builder ignored selected frame")
    require(first["visual_review"] == "pending", "An automatic result claimed visual approval")
    require(any("keys inactive" in w for w in first["warnings"]), "Inactive camera keys missed")
    require(Path(first["notes"]).is_file(), "No handoff for another session")
    snapshot = Path(first["builder"])
    original = Path(first["source"])
    before = original.read_bytes()
    script.write_text(TINY_SCENE.replace('= "QUATERNION"', '= "XYZ"'), encoding="utf-8")
    take = invoke("build", script, "--frames", 1, 6, 12, *options)
    source = Path(take["source"])
    require(source != original and not take["warnings"], "Revised take lost or still broken")
    require(snapshot.read_text(encoding="utf-8") == TINY_SCENE, "Old script changed")
    require(original.read_bytes() == before, "Old Blender file changed")
    report = json.loads(Path(take["report"]).read_text(encoding="utf-8"))
    require(report["prior"] == first["report"], "Lost comparison across versions")
    checked = source.read_bytes()
    reverse = invoke("preview", source, "--view", "Reverse", "--frames", 1, *options)
    require(reverse["folder"] != take["folder"], "Camera previews share a cache key")
    require(reverse["active_view"] == "Reverse", "Wrong preview camera")
    require(Path(reverse["images"][0]).read_bytes() != Path(take["images"][0]).read_bytes(),
            "Timeline marker silently overrode preview camera")

    def preview_clip():
        return invoke("clip", source, "--frames", 1, 12, *options)

    clip = preview_clip()
    movie = clip["movie"]
    require(movie["frames"] == 12 and movie["size"] == [192, 108], "Invalid clip metadata")
    require(len(clip["rendered"]) == 9 and clip["reused"] == [1, 6, 12], "Shot frames discarded")
    require(command(REVIEW, "--track", clip["camera"])["camera"]["last"] == 12, "Track missing")
    require(Path(movie["file"]).stat().st_size > 100, "Missing MP4")
    viewer = invoke("deliver", clip["report"], "--title", "New film", "--poster", 6)
    page = Path(viewer["page"]).read_text(encoding="utf-8")
    require("<video" in page and Path(movie["file"]).name in page, "Clip missing from viewer")
    require("000006.png" in page and "new%20idea.blend" in page, "Viewer paths do not match")
    require("REVIEW.md" in page and str(root) not in page, "Non-portable viewing page")
    repeat = preview_clip()
    require(repeat["movie"]["reused"] and not repeat["rendered"], "Repeated work")
    (Path(clip["folder"]) / "000007.png").write_bytes(b"incomplete")
    fixed = preview_clip()
    require(fixed["rendered"] == [7], "Repair changed good frames")
    require(checked == source.read_bytes(), "Preview changed the project")
    return dict(takes=2, views=take["views"], clip_frames=movie["frames"], repaired=fixed["rendered"])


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
    custom = check_authored_scene(invoke, root, options)
    print(
        json.dumps(
            dict(
                status="ok",
                device=device,
                comparison=stats["comparison"],
                authored=custom,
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
