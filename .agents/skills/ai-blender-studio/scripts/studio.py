# SPDX-License-Identifier: GPL-3.0-or-later
"""Run with Python 3.11+. The Blender worker never saves an input file."""
import argparse
from datetime import datetime, timezone
import hashlib
import gzip
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import shutil
import struct
import zlib
import tempfile

from resources import MIB, blender_path, budget, exclusive, execute, snapshot

VERSION = "0.2.1"
TOOLS = Path(__file__).resolve().parent
WORKER = TOOLS / "worker.py"
PROJECT_FOLDERS = (
    "originals",
    "assets/models",
    "assets/materials",
    "animation",
    "lights",
    "cameras",
    "world/zones",
    "shots",
    "post",
    "audio",
    "cache",
    "renders",
    "reports",
    "research",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compact_log(path):
    """Keep small logs readable. Never discard a log without checking the new copy."""
    archive = path.with_suffix(".log.gz")
    if not path.is_file() or path.stat().st_size < MIB or archive.exists():
        return path
    try:
        with path.open("rb") as original, gzip.open(archive, "xb", compresslevel=3) as zipped:
            shutil.copyfileobj(original, zipped)
        with gzip.open(archive, "rb") as verify:
            matches = hashlib.file_digest(verify, "sha256").hexdigest() == digest(path)
        if matches and archive.stat().st_size < path.stat().st_size:
            path.unlink()
            return archive
        archive.unlink()
    except (OSError, EOFError, zlib.error):
        return path
    return path


def clip_progress(report):
    kept, made = len(report["reused"]), len(report["rendered"])
    total = len(report["requested"])
    print(f"clip: {kept + made}/{total} frames verified ({kept} reused, {made} rendered)",
          file=sys.stderr, flush=True)


def save(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    temp.replace(path)


def preview_png(path):
    """Validate the worker's own 8-bit RGB, non-interlaced Cycles output."""
    if path.stat().st_size > 4 * MIB:
        return False
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False
    i = 8
    pixels = bytearray()
    width = height = 0
    while i + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, i)
        end = i + 8 + size
        if (
            end + 4 > len(data)
            or zlib.crc32(data[i + 4 : end]) != struct.unpack_from(">I", data, end)[0]
        ):
            return False
        chunk = data[i + 8 : end]
        if i == 8 and kind != b"IHDR":
            return False
        if kind == b"IHDR":
            if i != 8 or size != 13:
                return False
            width, height, depth, mode, c, f, interlace = struct.unpack(">IIBBBBB", chunk)
            if not 0 < min(width, height) <= max(width, height) <= 640 or (
                depth,
                mode,
                c,
                f,
                interlace,
            ) != (8, 2, 0, 0, 0):
                return False
        elif kind == b"IDAT":
            pixels.extend(chunk)
        elif kind == b"IEND":
            if size or end + 4 != len(data) or not pixels:
                return False
            dec = zlib.decompressobj()
            stride = width * 3 + 1
            raw = dec.decompress(pixels, stride * height + 1)
            return (
                dec.eof
                and not dec.unused_data
                and len(raw) == stride * height
                and all(b <= 4 for b in raw[::stride])
            )
        i = end + 4
    return False


def valid_png(path, recorded):
    if not recorded or not path.is_file() or digest(path) != recorded:
        return False
    try:
        return preview_png(path)
    except (OSError, ValueError, struct.error, zlib.error):
        return False


def sources(src, audit):
    paths = {
        src,
        Path(__file__).resolve(),
        WORKER,
        TOOLS / "resources.py",
        *map(Path, audit["dependencies"]),
    }
    manifest = src.with_suffix(".deps.json")
    if manifest.exists():
        included = json.loads(manifest.read_text(encoding="utf-8-sig"))
        if not isinstance(included, list) or not included:
            raise ValueError(".deps.json needs a non-empty list of relative file names.")
        paths.add(manifest)
        for value in included:
            if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
                raise ValueError("Use relative file names in .deps.json")
            paths.add((src.parent / value).resolve())
    if any(not p.is_file() for p in paths):
        raise ValueError("Missing input. List existing files, not folders, in .deps.json.")
    return {str(p): digest(p) for p in sorted(paths)}


def growth(old, new):
    floors = dict(
        objects=10,
        faces=1000,
        unique_faces=1000,
        bytes=100000,
        dependency_bytes=MIB,
        load_s=0.1,
        rss_peak_mib=100,
        system_gpu_used_peak_mib=200,
        frame_s=0.5,
    )
    return [
        k
        for k, floor in floors.items()
        if old.get(k) is not None
        and new.get(k) is not None
        and new[k] - old[k] > max(floor, 0.25 * old[k])
    ]


def key_for(inputs, blender, device, driver, view=None):
    data = json.dumps([inputs, blender, device, driver, view], sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()[:20]


def check_frames(frames):
    frames = sorted(set(frames))
    if len(frames) > 8 or any(abs(f) > 1048574 for f in frames):
        raise ValueError("Preview only: request at most eight valid frames.")
    return frames


def clip_frames(bounds, fps):
    first, last = bounds
    count = last - first + 1
    if first < 0 or count < 2 or count > 192 or fps <= 0 or count / fps > 8.001:
        raise ValueError("Choose a short motion sample: 2–192 frames, at most 8 s, starting at 0 or later.")
    return list(range(first, last + 1))


def init_workspace(root):
    for folder in PROJECT_FOLDERS:
        (root / folder).mkdir(parents=True, exist_ok=True)
    return {"workspace": str(root), "directories": list(PROJECT_FOLDERS)}


def preview_ram(measured):
    """Keep a conservative margin even when warm renders used very little RAM."""
    if not measured:
        return 2048
    return max(1536, int(measured * 1.35), measured + 512)


def preview(exe, src, device, report, prior, files, record, log, needs):
    audit = report["audit"]
    if audit["simulation_review"] or any(w.startswith("declare") for w in audit["warnings"]):
        if not src.with_suffix(".deps.json").is_file():
            raise ValueError(
                "Review simulations/sequences, then declare baked files in .deps.json."
            )
    samples = prior.get("frame_s", 0) or 0
    if samples * len(files) > 300:
        raise ValueError("Estimated preview exceeds five minutes. Request fewer frames.")
    textures = sum(x * y * 16 for x, y in audit["textures"].values()) // MIB
    geometry = audit["base_triangles"] * 160 // MIB
    needs.update(
        ram=max(
            1024 + src.stat().st_size * 6 // MIB,
            audit["rss_peak_mib"] + 1024 + textures + geometry,
            preview_ram(prior.get("rss_peak_mib") if prior.get("inputs") == report["inputs"] else None),
        ),
        gpu=1024 + textures + geometry if device == "OPTIX" else 0,
    )
    current = snapshot(log.parent)
    limits = report["limits_mib"] = budget(current, needs)
    with tempfile.TemporaryDirectory(dir=log.parent) as temporary:
        jobs = [[i, str(Path(temporary) / p.name)] for i, p in files.items()]
        payload = dict(source=str(src), mode="preview", jobs=jobs, device=device, asset=False,
                       view=report.get("view"))
        try:
            perf = execute(exe, WORKER, payload, log, limits)
        finally:
            if sources(src, audit) != report["inputs"]:
                raise RuntimeError("Inputs changed during render. Results were discarded.")
            # Retain complete, decodable frames if later frames were interrupted.
            for i, raw in jobs:
                tmp = Path(raw)
                if tmp.is_file():
                    code = digest(tmp)
                    if valid_png(tmp, code):
                        tmp.replace(files[i])
                        record[str(i)] = code
                        report["rendered"].append(i)
                        save(files[i].parent / "checksums.json", record)
    if "preview" in report:
        last = report["preview"]
        perf["times"].update(last["times"])
        perf["wall_s"] = round(perf["wall_s"] + last["wall_s"], 3)
    report["preview"] = perf
    report["frame_s"] = round(statistics.mean(perf["times"].values()), 4)
    for field in ("rss_peak_mib", "system_gpu_used_peak_mib"):
        peaks = [n for n in [report.get(field), perf.get(field)] if n is not None]
        report[field] = max(peaks, default=None)


def encode_preview(exe, files, record, report, log):
    folder = next(iter(files.values())).parent
    rate = report["audit"]["rate"]
    hashes = [record[str(i)] for i in files]
    fingerprint = hashlib.sha256(json.dumps([hashes, rate]).encode()).hexdigest()[:16]
    stem = f"clip-{min(files):06d}-{max(files):06d}-{fingerprint}"
    target, manifest = folder / (stem + ".mp4"), folder / (stem + ".json")
    if target.exists() or manifest.exists():
        if target.is_file() and manifest.is_file():
            previous = json.loads(manifest.read_text(encoding="utf-8"))
            if previous["sha256"] == digest(target):
                return previous | {"reused": True}
        raise ValueError("The clip or receipt was modified. Keep it and choose another --out.")
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        movie = Path(temp) / "preview.mp4"
        config = dict(source=str(movie), mode="encode", images=list(map(str,files.values())), rate=rate)
        limits = budget(snapshot(folder), dict(ram=1024, gpu=0, disk=512))
        result = execute(exe, WORKER, config, log, limits)
        if abs(result["fps"] - report["audit"]["fps"]) > 0.01:
            raise ValueError("Encoded frame rate differs from the scene.")
        if sources(Path(report["source"]), report["audit"]) != report["inputs"] or any(
            not valid_png(p, record[str(i)]) for i, p in files.items()
        ):
            raise ValueError("Inputs changed while assembling the clip.")
        result.update(file=str(target), sha256=digest(movie), reused=False)
        with target.open("xb") as stream, movie.open("rb") as video:
            shutil.copyfileobj(video, stream)
        save(manifest, result)
        return result


def report_name(src):
    return src.stem + "-" + hashlib.sha256(str(src).encode()).hexdigest()[:8]


def last_report(reports, mode, device, view):
    for previous in sorted(reports.glob("*Z.json"), reverse=True):
        item = json.loads(previous.read_text(encoding="utf-8"))
        if (
            item.get("status") in ("ok", "review")
            and item["mode"] == mode
            and item["device"] == device
            and item.get("view") == view
            and (mode != "preview" or item.get("frame_s"))
        ):
            return item
    return {}


def process(exe, src, out, frames=(), device="CPU", fixture=None, track=None, *,
            builder=None, view=None, clip=None, previous_take=None):
    frames = check_frames(frames)
    src = src.resolve()
    if src.suffix.lower() != ".blend" or (not (fixture or builder) and not src.is_file()):
        raise ValueError("Expected an existing .blend project.")
    if track and not 1 <= track[1] - track[0] + 1 <= 720:
        raise ValueError("Camera trace supports 1 to 720 consecutive frames per audit.")
    if (fixture or builder) and src.exists():
        raise ValueError("Refusing to replace an existing project.")
    name = report_name(src)
    reports = out / "reports" / name
    reports.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = reports / (stamp + ".json")
    log = path.with_suffix(".log")
    mode = "preview" if frames or builder or clip else "audit"
    old = last_report(reports, mode, device, view)
    baseline = old or previous_take or {}
    report = dict(
        version=VERSION,
        status="blocked",
        source=str(src),
        report=str(path),
        mode=mode,
        device=device,
        requested=frames,
        view=view,
        prior=baseline.get("report"),
    )
    try:
        size = src.stat().st_size if src.exists() else 0
        sha = digest(src) if size else None
        measured = old.get("rss_peak_mib") if sha and old.get("inputs", {}).get(str(src)) == sha else None
        before = report["before"] = snapshot(out)
        needs = report["estimate_mib"] = dict(
            ram=max(
                preview_ram(measured) if mode == "preview" else 1024,
                1024 + size * 6 // MIB,
                int((measured or 0) * 1.3),
            ),
            gpu=0,
            disk=512 + size * 2 // MIB + len(frames) * 4,
        )
        limits = report["limits_mib"] = budget(before, needs)
        config = dict(source=str(src), mode="audit", fixture=fixture, asset=mode=="audit",
                      track=track, builder=str(builder) if builder else None, view=view)
        audit = report["audit"] = execute(exe, WORKER, config, log, limits)
        if audit["errors"]:
            raise ValueError(" | ".join(audit["errors"]))
        if builder and not frames:
            frames = [max(audit["start"], min(audit["end"], audit["current"]))]
        if clip:
            frames = clip_frames(clip, audit["fps"])
            needs["disk"] += 4 * len(frames)
        report["requested"] = frames
        if frames and (frames[0] < audit["start"] or frames[-1] > audit["end"]):
            raise ValueError(f"Scene frame range is {audit['start']}..{audit['end']}.")
        inputs = report["inputs"] = sources(src, audit)
        if sha and inputs[str(src)] != sha:
            raise RuntimeError("Project changed during audit.")
        if fixture:
            save(src.with_suffix(".generated.json"), {"sha256": inputs[str(src)]})
        if "camera" in audit:
            track_path = path.with_suffix(".camera.json")
            save(track_path, audit.pop("camera"))
            report["camera"] = str(track_path)
        for field in (
            "objects",
            "faces",
            "unique_faces",
            "load_s",
            "rss_peak_mib",
            "system_gpu_used_peak_mib",
        ):
            report[field] = audit[field]
        report.update(
            bytes=src.stat().st_size,
            dependency_bytes=sum(
                Path(p).stat().st_size
                for p in inputs
                if Path(p) not in {src, WORKER, TOOLS / "resources.py", Path(__file__).resolve()}
            ),
        )
        if frames:
            driver = (before["gpu"] or {}).get("driver") if device == "OPTIX" else None
            key = key_for(inputs, audit["blender"], device, driver, view)
            folder = out / "renders" / name / key
            folder.mkdir(parents=True, exist_ok=True)
            files = {i: folder / f"{i:06d}.png" for i in frames}
            sums = folder / "checksums.json"
            record = json.loads(sums.read_text(encoding="utf-8")) if sums.is_file() else {}
            missing = {i: p for i, p in files.items() if not valid_png(p, record.get(str(i)))}
            report.update(
                folder=str(folder),
                pending_before=list(missing),
                rendered=[],
                reused=sorted(set(files) - set(missing)),
            )
            pending = list(missing)
            report["status"] = "rendering"
            if clip:
                clip_progress(report)
            while pending:
                # Reuse the bounded preview worker and keep verified batches across interruptions.
                batch, pending = pending[:8], pending[8:]
                prior = report if report.get("frame_s") else old
                preview(exe, src, device, report, prior,
                        {i: missing[i] for i in batch}, record, log, needs)
                save(path, report)
                if clip:
                    clip_progress(report)
            if not all(valid_png(p, record.get(str(i))) for i, p in files.items()):
                raise ValueError("Missing or invalid frames after preview.")
            if clip:
                print("clip: verifying MP4", file=sys.stderr, flush=True)
                report["movie"] = encode_preview(exe, files, record, report, log)
        report["growth"] = growth(baseline, report)
        report["status"] = "review" if report["growth"] or audit["warnings"] else "ok"
        if log.is_file():
            report["log"] = str(compact_log(log))
        return report
    except Exception as err:
        report["status"] = "blocked"
        report["error"] = str(err)
        print(f"Blocked report: {path}", file=sys.stderr)
        raise
    finally:
        save(path, report)


def summary(report):
    selected = (
        "source",
        "status",
        "report",
        "folder",
        "camera",
        "movie",
        "unique_faces",
        "rendered",
        "reused",
        "growth",
        "bytes",
    )
    audit = report["audit"]
    result = {k: report[k] for k in selected if k in report}
    result.update(warnings=audit["warnings"], views=audit["views"],
                  active_view=audit["active_view"], fps=audit["fps"], range=[audit["start"],audit["end"]])
    if report.get("folder"):
        result["visual_review"] = "pending"
        seq = report["requested"]
        show = seq if len(seq) <= 8 else [seq[0], seq[len(seq)//2], seq[-1]]
        result["images"] = [str(Path(report["folder"])/f"{i:06d}.png") for i in show]
    return result


def build(exe, script, out, device, frames):
    """Snapshot a trusted author script, create a new take, reopen, inspect and render it."""
    script = script.resolve(strict=True)
    if script.suffix.lower() != ".py" or not script.is_file():
        raise ValueError("Expected a trusted local Python script defining build().")
    frames = check_frames(frames)
    folder = out / "shots" / script.stem
    if not folder.resolve().is_relative_to(out.resolve()):
        raise ValueError("Shot folder is outside the project.")
    budget(snapshot(out), dict(ram=2048, gpu=0, disk=512 + 4 * len(frames)))
    folder.mkdir(exist_ok=True, parents=True)
    versions = [int(p.name[1:]) for p in folder.glob("v*") if p.name[1:].isdigit()]
    previous = {}
    for number in sorted(versions, reverse=True):
        source = folder / f"v{number:03d}" / (script.stem + ".blend")
        if source.is_file():
            previous = last_report(out / "reports" / report_name(source), "preview", device, None)
            if previous:
                break
    take = folder / f"v{max(versions, default=0)+1:03d}"
    take.mkdir()
    snapshot_py = take / "build.py"
    shutil.copyfile(script, snapshot_py)
    src = take / (script.stem + ".blend")
    note = take / "REVIEW.md"
    try:
        report = process(exe, src, out, frames, device, builder=snapshot_py, previous_take=previous)
    except Exception as err:
        message = f"# {script.stem} · {take.name}\n\n技术检查或预览中断，待复核。{err}\n"
        if src.exists():
            message += f"\n已保存工程。修复问题后可使用 preview 继续检查 {src.name}。\n"
        note.write_text(message, encoding="utf-8")
        print(f"Review notes: {note}", file=sys.stderr)
        raise
    result = summary(report)
    result.update(builder=str(snapshot_py), notes=str(note))
    review = [
        f"# {script.stem} · {take.name}", "",
        f"- 工程 [{src.name}](<{src.name}>)，构建脚本 [build.py](build.py)",
        f"- 技术检查 `{result['status']}`。请打开实际画面再下视觉结论。",
        f"- 机位 {result['active_view']}，帧 {', '.join(map(str, report['requested']))}",
    ]
    for image in result["images"]:
        path = Path(image)
        review.append(f"- [F{path.stem}](<{Path(os.path.relpath(path, take)).as_posix()}>)")
    review.extend(["", "## 看图后填写", "", "待审。记录画面问题、改动、同帧复验和继续制作的入口。", ""])
    note.write_text("\n".join(review), encoding="utf-8")
    return result


def create(exe, out, device, look):
    """Create an original scene once; reuse the exact same render if still valid."""
    root = out / ("lantern-" + look)
    root.mkdir(parents=True, exist_ok=True)
    src = root / "lantern.blend"
    receipt = src.with_suffix(".generated.json")
    if src.exists() and (
        not receipt.exists() or json.loads(receipt.read_text())["sha256"] != digest(src)
    ):
        raise ValueError(
            "Keeping your edited scene. Use preview on it, or choose a different --out."
        )
    report = process(
        exe, src, out, [1], device, fixture=None if src.exists() else look, track=(1, 73)
    )
    result = summary(report)
    image = Path(report["folder"]) / "000001.png"
    # Keep a small, easy-to-find preview beside the .blend without clobbering edits.
    dest = root / "preview.png"
    if not dest.exists():
        with dest.open("xb") as stream, image.open("rb") as source:
            shutil.copyfileobj(source, stream)
    result["image"] = str(dest if digest(dest) == digest(image) else image)
    result["look"] = look
    return result


def demo(exe, out, device):
    try:
        from PIL import Image, ImageChops, ImageStat
    except ImportError as exc:
        raise ValueError(
            "Install Pillow for the comparison, or run create for a dependency-free scene."
        ) from exc
    root = out / "demo"
    root.mkdir(parents=True, exist_ok=True)
    results = {}
    for variant in ("copies", "shared"):
        src = root / (variant + ".blend")
        receipt = src.with_suffix(".generated.json")
        if src.exists():
            if not receipt.is_file() or json.loads(receipt.read_text())["sha256"] != digest(src):
                raise ValueError(
                    "The demo was edited. Choose another --out directory. Nothing overwritten."
                )
        report = process(exe, src, out, [1], device, fixture=variant if not src.exists() else None)
        results[variant] = summary(report)
    a, b = results.values()
    with Image.open(Path(a["folder"]) / "000001.png") as left, Image.open(
        Path(b["folder"]) / "000001.png"
    ) as right:
        diff = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
        results["comparison"] = dict(
            max_channel_delta=max(x[1] for x in diff.getextrema()),
            mean_channel_delta=round(statistics.mean(ImageStat.Stat(diff).mean), 5),
            unique_faces_saved=a["unique_faces"] - b["unique_faces"],
            file_reduction_pct=round((1 - b["bytes"] / a["bytes"]) * 100, 2),
        )
    save(root / "comparison.json", results)
    return results


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", action="version", version=VERSION)
    sub = cli.add_subparsers(dest="command", required=True)
    for name, desc in [
        ("build", "Run a trusted local Python build() in Blender, version, audit and render."),
        ("create", "Build the optional lantern alley example."),
        ("init", "Create project folders without overwriting files."),
        ("doctor", "Show Blender version and current resource headroom."),
        ("demo", "Build and render the two editable example files."),
        ("audit", "Inspect a trusted .blend file; optionally sample its camera."),
        ("preview", "Audit and render 1-8 small Cycles frames."),
        ("clip", "Render a short consecutive sample and assemble a silent MP4 in Blender."),
        ("deliver", "Create a local viewing page from a completed preview report."),
    ]:
        cmd = sub.add_parser(name, help=desc)
        cmd.add_argument("--out", type=Path, default=Path(".") if name=="deliver" else Path("runs"))
        if name == "deliver":
            cmd.add_argument("report", type=Path, help="Path to build, preview or clip report JSON.")
            cmd.add_argument("--title", help="Short title for the viewer and its filename.")
            cmd.add_argument("--poster", type=int, help="Poster frame from this report.")
            continue
        if name != "init":
            cmd.add_argument(
                "--blender", help="Blender executable; defaults to BLENDER_EXE or PATH."
            )
        if name == "create":
            cmd.add_argument("--look", choices=("dusk", "day"), default="dusk")
        if name in {"build", "preview", "clip", "demo", "create"}:
            cmd.add_argument("--device", choices=("cpu", "optix"), default="cpu")
        if name in {"audit", "preview", "clip", "build"}:
            cmd.add_argument("source", type=Path)
        if name in {"preview", "build"}:
            cmd.add_argument("--frames", type=int, nargs="+", required=name=="preview", default=[])
        if name == "preview":
            cmd.add_argument("--view", help="Render this scene camera without saving the change")
        if name == "clip":
            cmd.add_argument("--frames", type=int, nargs=2, required=True, metavar=("START", "END"))
        if name == "audit":
            cmd.add_argument("--track", type=int, nargs=2, metavar=("START", "END"))
    args = cli.parse_args(argv)
    out = args.out.resolve()
    if args.command == "deliver":
        from delivery import deliver

        try:
            return deliver(args.report, out, args.title, args.poster, digest, valid_png)
        except (KeyError, AttributeError, TypeError, IndexError) as err:
            raise ValueError("Expected a valid build, preview or clip report.") from err
    out.mkdir(parents=True, exist_ok=True)
    if args.command == "init":
        return init_workspace(out)
    exe = blender_path(args.blender)
    if args.command == "doctor":
        version = subprocess.check_output(
            [str(exe), "--version"], text=True, timeout=30
        ).splitlines()[0]
        state = snapshot(out)
        result = dict(version=VERSION, status="ok", blender=version, executable=str(exe),
                      resources_mib=state)
        if not version.startswith("Blender 4.5."):
            raise ValueError("Use Blender 4.5 LTS. Found " + version)
        try:
            result["cpu_limits_mib"] = budget(state, dict(ram=2048, gpu=0, disk=512))
        except ValueError as reason:
            result.update(status="blocked", error=str(reason))
            return result
        try:
            result["optix_budget_mib"] = budget(state, dict(ram=2048, gpu=1024, disk=512))["gpu"]
        except ValueError as reason:
            result["optix_note"] = str(reason)
        return result
    with exclusive():
        device = getattr(args, "device", "cpu").upper()
        if args.command == "build":
            return build(exe, args.source, out, device, args.frames)
        if args.command == "clip":
            return summary(process(exe, args.source, out, device=device, track=args.frames, clip=args.frames))
        if args.command == "create":
            return create(exe, out, device, args.look)
        if args.command == "demo":
            return demo(exe, out, device)
        return summary(
            process(
                exe,
                args.source,
                out,
                getattr(args, "frames", ()),
                device,
                track=getattr(args, "track", None),
                view=getattr(args, "view", None),
            )
        )


if __name__ == "__main__":
    try:
        response = main()
        print(json.dumps(response, ensure_ascii=not sys.stdout.isatty(), indent=2))
        if response.get("status") == "blocked":
            sys.exit(1)
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as err:
        sys.exit(f"blocked: {err}")
