# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only review of a numbered PNG sequence, a Blender camera trace, or a movie."""
import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
import shutil
import subprocess
import sys


def ranges(values):
    groups = []
    for n in sorted(set(values)):
        if groups and n == groups[-1][1] + 1:
            groups[-1][1] = n
        else:
            groups.append([n, n])
    return groups


def check_sequence(folder, first, last, digits=6):
    from PIL import Image

    previous = None
    dimensions = None
    missing, corrupt, repeated, changes = [], [], [], []
    for n in range(first, last + 1):
        path = folder / f"{n:0{digits}d}.png"
        if not path.is_file():
            missing.append(n)
            previous = None
            continue
        try:
            with Image.open(path) as im:
                if im.format != "PNG":
                    raise ValueError("Unexpected image type")
                im.verify()
            with Image.open(path) as im:
                im.load()
                shape = [im.width, im.height, im.mode]
                if dimensions is None:
                    dimensions = shape
                if shape != dimensions:
                    changes.append(n)
                current = hashlib.sha256(im.tobytes()).digest()
        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError):
            corrupt.append(n)
            previous = None
            continue
        if current == previous:
            repeated.append(n)
        previous = current
    return dict(
        first=first,
        last=last,
        format=dimensions,
        missing=ranges(missing),
        corrupt=ranges(corrupt),
        format_changes=ranges(changes),
        same_as_previous=ranges(repeated),
    )


def number(value):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Non-finite value")
    return value


def vector(values, size):
    if not isinstance(values, list) or len(values) != size:
        raise ValueError(f"Expected {size} components")
    return tuple(map(number, values))


def check_track(track, max_turn=20.0, max_speed=2.2, max_lens=6.0, origin=1):
    fps = number(track["fps"])
    scale = number(track.get("units_m", 1))
    if fps <= 0 or scale <= 0 or track.get("quaternion", "wxyz") != "wxyz":
        raise ValueError("Use positive fps, units_m and wxyz quaternions.")
    rows = track["frames"]
    if len(rows) < 2:
        raise ValueError("A motion review needs at least two frames.")
    peaks = {}
    flags = {}
    prev = None
    for row in rows:
        frame = row["frame"]
        if type(frame) is not int:
            raise ValueError("Frame numbers must be integers.")
        pos = vector(row["position"], 3)
        q = vector(row["rotation"], 4)
        norm = math.hypot(*q)
        lens = number(row["lens"])
        if norm < 1e-9 or lens <= 0:
            raise ValueError("Invalid rotation or focal length.")
        q = tuple(v / norm for v in q)
        if prev:
            pf, pp, pq, pl = prev
            if frame != pf + 1:
                raise ValueError(f"Camera samples must be consecutive. Check frames {pf}, {frame}.")
            # q and -q describe the same rotation.
            dot = min(1.0, abs(sum(a * b for a, b in zip(q, pq))))
            turn = math.degrees(2 * math.acos(dot)) * fps
            speed = math.dist(pos, pp) * fps * scale
            zoom = abs(lens - pl) * fps
            for key, value, threshold in [
                ("turn_deg_s", turn, max_turn),
                ("speed_m_s", speed, max_speed),
                ("lens_mm_s", zoom, max_lens),
            ]:
                if key not in peaks or value > peaks[key]["value"]:
                    peaks[key] = dict(
                        value=value, frame=frame, seconds=round((frame - origin) / fps, 4)
                    )
                if value > threshold + 1e-6:
                    flags.setdefault(key, []).append(frame)
        prev = frame, pos, q, lens
    for peak in peaks.values():
        peak["value"] = round(peak["value"], 5)
    return dict(
        first=rows[0]["frame"],
        last=rows[-1]["frame"],
        fps=fps,
        origin=origin,
        peaks=peaks,
        limits=dict(turn_deg_s=max_turn, speed_m_s=max_speed, lens_mm_s=max_lens),
        review_ranges={k: ranges(v) for k, v in flags.items()},
    )


def check_movie(path):
    exe = shutil.which("ffprobe")
    if not exe:
        raise ValueError("Movie inspection needs ffprobe on PATH.")
    cmd = [
        exe,
        "-v",
        "error",
        "-threads",
        "2",
        "-count_frames",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,avg_frame_rate,nb_read_frames,duration,channels:format=duration",
        "-of",
        "json",
        str(path.resolve()),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if result.returncode or result.stderr.strip():
        raise ValueError(f"Movie decode error: {result.stderr.strip()[:360]}")
    metadata = json.loads(result.stdout)
    streams = metadata["streams"]
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    if not video or int(video["nb_read_frames"]) <= 0:
        raise ValueError("No video frames decoded.")
    return dict(
        width=video["width"],
        height=video["height"],
        frames=int(video["nb_read_frames"]),
        fps=round(float(Fraction(video["avg_frame_rate"])), 6),
        video=video["codec_name"],
        seconds=number(video.get("duration") or metadata["format"]["duration"]),
        audio=[s for s in streams if s["codec_type"] == "audio"],
    )


def example_track(eased=False):
    """Three seconds at 24 fps with a deliberately fast pan. No scene data."""
    frames = []
    for i in range(73):
        span = 66 if eased else 12
        u = max(0.0, min(1.0, (i - 36.5) / span + 0.5))
        yaw = math.radians(24 * u * u * (3 - 2 * u))
        frames.append(
            dict(
                frame=i + 1,
                position=[0, i / 30, 1.6],
                rotation=[math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)],
                lens=30,
            )
        )
    return dict(fps=24, units_m=1, quaternion="wxyz", frames=frames)


def run(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sequence", type=Path)
    cli.add_argument("--start", type=int)
    cli.add_argument("--end", type=int)
    cli.add_argument("--digits", type=int, default=6)
    track = cli.add_mutually_exclusive_group()
    track.add_argument("--track", type=Path)
    track.add_argument(
        "--example", action="store_true", help="Use the built-in synthetic camera move."
    )
    cli.add_argument(
        "--eased", action="store_true", help="Spread the same example turn over 2.75 s."
    )
    cli.add_argument("--origin", type=int, default=1, help="Frame corresponding to time zero.")
    cli.add_argument("--turn", type=number, default=20.0, help="Degrees per second.")
    cli.add_argument("--speed", type=number, default=2.2, help="Metres per second.")
    cli.add_argument("--lens", type=number, default=6.0, help="Millimetres per second.")
    cli.add_argument("--movie", type=Path)
    cli.add_argument("--expect-frames", type=int)
    cli.add_argument("--expect-fps", type=number)
    cli.add_argument("--expect-size", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"))
    cli.add_argument("--require-audio", action="store_true")
    args = cli.parse_args(argv)
    if args.eased and not args.example:
        cli.error("--eased only applies to --example")
    if not any((args.sequence, args.track, args.movie, args.example)):
        cli.error("Choose --example, --sequence, --track or --movie.")
    if not args.movie and (
        args.expect_frames is not None
        or args.expect_fps is not None
        or args.expect_size
        or args.require_audio
    ):
        cli.error("Movie expectations need --movie.")
    if not args.sequence and (args.start is not None or args.end is not None):
        cli.error("--start and --end require --sequence.")
    if min(args.turn, args.speed, args.lens) <= 0:
        cli.error("Review thresholds must be positive.")
    errors = []
    warnings = []
    result = {}
    if args.sequence:
        if (
            not args.sequence.is_dir()
            or args.start is None
            or args.end is None
            or not (0 <= args.end - args.start < 1000000 and 1 <= args.digits <= 12)
        ):
            cli.error(
                "Provide a sequence folder with --start N --end M and a valid --digits value."
            )
        seq = result["sequence"] = check_sequence(args.sequence, args.start, args.end, args.digits)
        errors.extend(k for k in ("missing", "corrupt", "format_changes") if seq[k])
        if seq["same_as_previous"]:
            warnings.append("Inspect repeated frames. Held poses can be intentional.")
    if args.track or args.example:
        trace = (
            example_track(args.eased)
            if args.example
            else json.loads(args.track.read_text(encoding="utf-8-sig"))
        )
        if args.example:
            result["example"] = "Synthetic 3 s " + ("eased" if args.eased else "fast") + " pan."
        result["camera"] = check_track(trace, args.turn, args.speed, args.lens, args.origin)
        if result["camera"]["review_ranges"]:
            warnings.append("Review the indicated moves at normal speed, including the approach.")
    if args.movie:
        video = result["movie"] = check_movie(args.movie)
        if args.expect_frames is not None and video["frames"] != args.expect_frames:
            errors.append("Unexpected movie frame count")
        if args.expect_fps is not None and abs(video["fps"] - args.expect_fps) > 0.001:
            errors.append("Unexpected average frame rate")
        if args.expect_size and args.expect_size != [video["width"], video["height"]]:
            errors.append("Unexpected movie dimensions")
        if args.require_audio and not video["audio"]:
            errors.append("No audio stream")
    return dict(
        status="blocked" if errors else "review" if warnings else "ok",
        errors=errors,
        warnings=warnings,
        **result,
    )


if __name__ == "__main__":
    try:
        report = run()
    except (
        OSError,
        ImportError,
        ValueError,
        TypeError,
        KeyError,
        ZeroDivisionError,
        subprocess.SubprocessError,
    ) as error:
        report = {"status": "blocked", "errors": [str(error)]}
    print(json.dumps(report, indent=2, ensure_ascii=not sys.stdout.isatty(), allow_nan=False))
    sys.exit(1 if report["status"] == "blocked" else 0)
