# SPDX-License-Identifier: GPL-3.0-or-later
"""Limits apply to our background process. Never terminate another application."""
import contextlib
import json
import os
from pathlib import Path
import platform
import sys
import shutil
import subprocess
import tempfile
import time

import psutil

MIB = 1 << 20
RAM_RESERVE = 6144
GPU_RESERVE = 1536
DISK_RESERVE = 51200
SYSTEM_RESERVE = 10240
THREADS = max(1, min(8, (os.cpu_count() or 2) // 2))


def blender_path(explicit=None):
    path = explicit or os.getenv("BLENDER_EXE") or "blender"
    exe = shutil.which(str(path))
    if path == "blender" and not exe and sys.prefix != sys.base_prefix:
        config = Path(sys.prefix) / "blender.txt"
        if config.is_file():
            configured = Path(config.read_text(encoding="utf-8-sig").strip())
            if configured.is_absolute() and configured.is_file():
                exe = configured
    if not exe and os.name == "nt" and path == "blender":
        default = (
            Path(os.getenv("ProgramFiles", "C:/Program Files"))
            / "Blender Foundation"
            / "Blender 4.5"
            / "blender.exe"
        )
        if default.is_file():
            exe = default
    if not exe:
        raise ValueError("Blender 4.5 not found. Set BLENDER_EXE or use --blender PATH.")
    return Path(exe).resolve()


def gpu_snapshot():
    if not shutil.which("nvidia-smi"):
        return None
    try:
        raw = (
            subprocess.check_output(
                [
                    "nvidia-smi",
                    "--query-gpu=name,driver_version,memory.total,memory.used,utilization.gpu",
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                timeout=5,
                stderr=subprocess.DEVNULL,
            )
            .strip()
            .splitlines()
        )
        if len(raw) != 1:
            return None  # Do not guess which device Blender will select.
        name, driver, total, used, pct = map(str.strip, raw[0].split(","))
        return dict(model=name, driver=driver, total=int(total), used=int(used), load=int(pct))
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def snapshot(output):
    ram = psutil.virtual_memory()
    system = os.getenv("SystemDrive", "") + "/"
    return dict(
        cpu=platform.processor() or platform.machine(),
        total_threads=os.cpu_count(),
        threads=THREADS,
        ram=ram.total // MIB,
        available=ram.available // MIB,
        disk=shutil.disk_usage(output).free // MIB,
        system_disk=shutil.disk_usage(system).free // MIB,
        gpu=gpu_snapshot(),
    )


def budget(state, needs):
    limits = dict(
        ram=min(state["ram"] // 2, state["available"] - RAM_RESERVE),
        disk=min(state["disk"] // 2, state["disk"] - DISK_RESERVE),
        gpu=0,
    )
    if state["system_disk"] < SYSTEM_RESERVE:
        raise ValueError("System disk has less than 10 GiB free.")
    card = state["gpu"]
    if needs["gpu"]:
        if not card:
            raise ValueError(
                "OptiX previews require a single monitored NVIDIA card. Use --device cpu."
            )
        if card["load"] >= 90:
            raise ValueError("GPU busy, defer the OptiX preview.")
        limits["gpu"] = min(card["total"] * 3 // 4, card["total"] - card["used"] - GPU_RESERVE)
    for key, required in needs.items():
        if required > limits[key]:
            raise ValueError(f"{key}: need {required} MiB, available budget {limits[key]} MiB")
    return limits


@contextlib.contextmanager
def exclusive():
    # One lock per OS temp directory, shared across checkouts; released on exit.
    path = Path(tempfile.gettempdir()) / "ai-blender-studio-preview.lock"
    with path.open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Another AI Blender Studio job is running.") from exc
        yield


def execute(exe, worker, config, log, limits, timeout=600):
    with tempfile.TemporaryDirectory(dir=log.parent) as scratch:
        cfg = Path(scratch) / "request.json"
        out = Path(scratch) / "result.json"
        cfg.write_text(json.dumps(dict(config, result=str(out))), encoding="utf-8")
        cmd = [
            str(exe),
            "-b",
            "--factory-startup",
            "-noaudio",
            "--disable-autoexec",
            "-t",
            str(THREADS),
            "--python-exit-code",
            "7",
            "-P",
            str(worker),
            "--",
            str(cfg),
        ]
        start = time.monotonic()
        peak = 0
        device_peak = None
        with log.open("ab") as stream:
            process = subprocess.Popen(cmd, stdout=stream, stderr=subprocess.STDOUT)
            try:
                monitor = psutil.Process(process.pid)
                while process.poll() is None:
                    try:
                        mem = monitor.memory_info()
                        peak = max(peak, mem.rss // MIB, getattr(mem, "peak_wset", 0) // MIB)
                    except psutil.NoSuchProcess:
                        break
                    state = snapshot(log.parent)
                    gpu = state["gpu"]
                    if gpu:
                        device_peak = max(device_peak or 0, gpu["used"])
                    if (
                        peak > limits["ram"]
                        or state["available"] < RAM_RESERVE
                        or state["disk"] < DISK_RESERVE
                        or state["system_disk"] < SYSTEM_RESERVE
                        or (limits["gpu"] and (not gpu or gpu["total"] - gpu["used"] < GPU_RESERVE))
                    ):
                        raise RuntimeError("Resource reserve reached. Background job stopped.")
                    if time.monotonic() - start > timeout:
                        raise RuntimeError("Background job timed out.")
                    try:
                        process.wait(timeout=0.45)
                    except subprocess.TimeoutExpired:
                        pass
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait()
        if process.returncode or not out.is_file():
            raise RuntimeError(f"Blender exited {process.returncode}. Inspect {log}")
        return dict(
            json.loads(out.read_text(encoding="utf-8")),
            rss_peak_mib=peak,
            system_gpu_used_peak_mib=device_peak,
            wall_s=round(time.monotonic() - start, 3),
        )
