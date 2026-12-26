# SPDX-License-Identifier: GPL-3.0-or-later
"""Limits apply to our background process. Never terminate another application."""
import contextlib
import json
import os
from pathlib import Path
import platform
import re
import sys
import shutil
import subprocess
import tempfile
import time

try:
    import psutil
except ModuleNotFoundError:
    psutil = None

MIB = 1 << 20
RAM_RESERVE = 6144
COMMIT_RESERVE = 2048
GPU_RESERVE = 1536
DISK_RESERVE = 51200
SYSTEM_RESERVE = 10240
THREADS = max(1, min(8, (os.cpu_count() or 2) // 2))


def portable_blender(roots):
    """Look only in the conventional Tools/Blender-4.5.x folders, never crawl a drive."""
    candidates = []
    for root in roots:
        for directory in (root / "Tools").glob("blender-4.5.*"):
            match = re.fullmatch(r"blender-4\.5\.(\d+)-windows-(?:x64|arm64)", directory.name, re.I)
            exe = directory / "blender.exe"
            if match and exe.is_file() and not exe.is_symlink() and exe.resolve() == exe:
                candidates.append((int(match[1]), exe))
    return max(candidates, default=(None, None))[1]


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
        else:
            import ctypes

            mask = ctypes.windll.kernel32.GetLogicalDrives()
            fixed = (Path(f"{chr(65+i)}:/") for i in range(26) if mask & (1 << i))
            exe = portable_blender(
                root for root in fixed if ctypes.windll.kernel32.GetDriveTypeW(str(root)) == 3
            )
    if not exe and path == "blender" and sys.platform == "darwin":
        installed = Path("/Applications/Blender.app/Contents/MacOS/Blender")
        if installed.is_file():
            exe = installed
    if not exe:
        raise ValueError(
            "Blender 4.5 LTS not found. Check existing installs first. "
            "Pass --blender PATH to the executable without changing global settings."
        )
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


def available_memory():
    """Total and available bytes. No pip install needed on Windows or Linux."""
    if psutil:
        mem = psutil.virtual_memory()
        return mem.total, mem.available
    if os.name == "nt":
        import ctypes

        m = (ctypes.c_ulonglong * 8)(64)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(m):
            raise ctypes.WinError()
        return m[1], m[2]
    if sys.platform.startswith("linux"):
        fields = _proc_kib(Path("/proc/meminfo"))
        return fields["MemTotal"] * 1024, fields["MemAvailable"] * 1024
    raise ValueError("Install psutil in the project's Python environment to monitor available RAM.")


def _proc_kib(path):
    fields = {}
    for row in path.read_text().splitlines():
        key, _, suffix = row.partition(":")
        words = suffix.split()
        if len(words) == 2 and words[1] == "kB":
            fields[key] = int(words[0])
    return fields


def peak_bytes(proc):
    if psutil:
        try:
            mem = psutil.Process(proc.pid).memory_info()
            return max(mem.rss, getattr(mem, "peak_wset", 0))
        except psutil.NoSuchProcess:
            return 0
    if os.name == "nt":
        import ctypes

        # PROCESS_MEMORY_COUNTERS has two DWORDs then eight SIZE_T fields.
        class Counters(ctypes.Structure):
            _fields_ = [
                ("size", ctypes.c_uint32),
                ("faults", ctypes.c_uint32),
                ("values", ctypes.c_size_t * 8),
            ]

        counters = Counters()
        counters.size = ctypes.sizeof(counters)
        handle = ctypes.c_void_p(int(proc._handle))
        if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.size):
            return counters.values[0]
        if proc.poll() is None:
            raise ctypes.WinError()
        return 0
    try:
        return _proc_kib(Path(f"/proc/{proc.pid}/status")).get("VmHWM", 0) * 1024
    except (FileNotFoundError, ProcessLookupError):
        return 0


def snapshot(output):
    total, available = available_memory()
    system = os.getenv("SystemDrive", "") + "/"
    state = dict(
        cpu=platform.processor() or platform.machine(),
        total_threads=os.cpu_count(),
        threads=THREADS,
        ram=total // MIB,
        available=available // MIB,
        disk=shutil.disk_usage(output).free // MIB,
        system_disk=shutil.disk_usage(system).free // MIB,
        gpu=gpu_snapshot(),
    )
    if os.name == "nt":
        import ctypes

        m = (ctypes.c_ulonglong * 8)(64)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(m):
            raise ctypes.WinError()
        state["commit_available"] = m[4] // MIB
    return state


def budget(state, needs):
    limits = dict(
        ram=min(state["ram"] // 2, state["available"] - RAM_RESERVE),
        disk=min(state["disk"] // 2, state["disk"] - DISK_RESERVE),
        gpu=0,
    )
    if state["system_disk"] < SYSTEM_RESERVE:
        raise ValueError("System disk has less than 10 GiB free.")
    if "commit_available" in state:
        headroom = state["commit_available"] - COMMIT_RESERVE
        if needs["ram"] > headroom:
            raise ValueError(
                f"Windows commit: {state['commit_available']} MiB available, "
                f"reserve {COMMIT_RESERVE} MiB, job needs {needs['ram']} MiB, "
                f"short by {needs['ram'] - headroom} MiB"
            )
        limits["ram"] = min(limits["ram"], headroom)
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
            free, reserve = {
                "ram": (state["available"], RAM_RESERVE),
                "disk": (state["disk"], DISK_RESERVE),
                "gpu": (card["total"] - card["used"] if card else 0, GPU_RESERVE),
            }[key]
            raise ValueError(
                f"{key}: {free} MiB available, reserve {reserve} MiB, job needs {required} MiB, "
                f"usable budget {max(0, limits[key])} MiB, short by {required - limits[key]} MiB"
            )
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


def stop_reason(state, limits, peak):
    """Report the actual measured limit, distinguishing missing telemetry from low VRAM."""
    if peak > limits["ram"]:
        return f"Blender peak RAM {peak} MiB exceeds the {limits['ram']} MiB job limit"
    for label, key, reserve in (
        ("RAM", "available", RAM_RESERVE),
        ("Output disk", "disk", DISK_RESERVE),
        ("System disk", "system_disk", SYSTEM_RESERVE),
    ):
        free = state[key]
        if free < reserve:
            return f"{label}: {free} MiB free, reserve {reserve} MiB"
    if state.get("commit_available", COMMIT_RESERVE) < COMMIT_RESERVE:
        return "Windows commit reserve below 2 GiB"
    if limits["gpu"]:
        gpu = state["gpu"]
        if not gpu:
            return "Cannot read a single NVIDIA GPU. Check nvidia-smi or retry the preview on CPU"
        free = gpu["total"] - gpu["used"]
        if free < GPU_RESERVE:
            return f"GPU: {free} MiB free, reserve {GPU_RESERVE} MiB"
    return None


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
                while process.poll() is None:
                    peak = max(peak, peak_bytes(process) // MIB)
                    state = snapshot(log.parent)
                    gpu = state["gpu"]
                    if gpu:
                        device_peak = max(device_peak or 0, gpu["used"])
                    reason = stop_reason(state, limits, peak)
                    if reason:
                        message = f"Background job stopped. {reason}."
                        stream.write(("\n" + message + "\n").encode("utf-8"))
                        raise RuntimeError(message)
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
