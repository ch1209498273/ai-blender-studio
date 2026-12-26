# SPDX-License-Identifier: GPL-3.0-or-later
"""Fast tests. No Blender, shell network, project files, or GPU required."""
import gzip
import json
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

SKILLS = Path(__file__).resolve().parents[1] / ".agents" / "skills"
sys.path.insert(0, str(SKILLS / "ai-blender-studio" / "scripts"))
sys.path.insert(0, str(SKILLS / "blender-shot-review" / "scripts"))

import resources
import review
import studio


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.state = dict(
            ram=32000,
            available=18000,
            disk=300000,
            system_disk=50000,
            gpu=dict(load=30, total=8192, used=1024),
        )
        self.needs = dict(ram=2048, gpu=1024, disk=600)

    def test_guard_explains_the_actual_stop(self):
        limits = resources.budget(self.state, self.needs)
        why = resources.stop_reason
        self.assertIsNone(why(self.state, limits, 1000))
        self.assertIn("peak RAM", why(self.state, limits, limits["ram"] + 1))
        for field, label in [
            ("disk", "Output disk"),
            ("system_disk", "System disk"),
            ("available", "RAM"),
        ]:
            self.assertIn(label + ": 30 MiB", why({**self.state, field: 30}, limits, 1000))
        self.assertIn(
            "GPU: 92 MiB", why(dict(self.state, gpu=dict(total=8192, used=8100)), limits, 1000)
        )
        self.assertIn("nvidia-smi", why(dict(self.state, gpu=None), limits, 1000))
        self.assertIsNone(why(dict(self.state, gpu=None), dict(limits, gpu=0), 1000))

    def test_shared_lock(self):
        with tempfile.TemporaryDirectory() as td, patch.object(
            resources.tempfile, "gettempdir", return_value=td
        ):
            with resources.exclusive(), self.assertRaisesRegex(RuntimeError, "Another"):
                with resources.exclusive():
                    self.fail("Two Blender jobs acquired the same lock")
            with resources.exclusive():
                pass

    def test_safety_reserves(self):
        self.assertEqual(
            resources.budget(self.state, self.needs), dict(ram=11856, gpu=5632, disk=150000)
        )
        for change in (
            dict(available=8191),
            dict(system_disk=10239),
            dict(disk=51799),
            dict(gpu=None),
            dict(gpu=dict(load=99, total=8000, used=0)),
            dict(gpu=dict(load=5, total=8000, used=6100)),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                resources.budget(self.state | change, self.needs)

    def test_cpu_does_not_require_nvidia(self):
        result = resources.budget(self.state | {"gpu": None}, self.needs | {"gpu": 0})
        self.assertEqual(result["gpu"], 0)

    def test_available_commit_and_measured_previews(self):
        with self.assertRaisesRegex(ValueError, "Windows commit"):
            resources.budget(self.state | {"commit_available": 4095}, self.needs)
        limits = resources.budget(self.state | {"commit_available": 4096}, self.needs)
        self.assertEqual(limits["ram"], 2048)
        self.assertIn("commit", resources.stop_reason(
            self.state | {"commit_available": 2047}, limits, 1000))
        self.assertEqual(studio.preview_ram(None), 2048)
        self.assertEqual(studio.preview_ram(980), 1536)
        self.assertGreaterEqual(studio.preview_ram(2000), 2700)
        with self.assertRaisesRegex(ValueError, "reserve 2048 MiB.+short by 2692 MiB"):
            resources.budget(self.state | {"commit_available": 1404}, self.needs)
        with self.assertRaisesRegex(ValueError, "usable budget 0 MiB, short by 2049 MiB"):
            resources.budget(self.state | {"available": 6143}, self.needs)

    def test_short_clip_inclusive_bounds(self):
        self.assertEqual(studio.clip_frames([3, 6], 24), [3, 4, 5, 6])
        self.assertEqual(len(studio.clip_frames([0, 191], 24)), 192)
        for args in [([-1, 3], 24), ([3, 3], 24), ([1, 193], 60), ([0, 96], 12), ([1, 3], 0)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                studio.clip_frames(*args)

    def test_limits_and_growth(self):
        self.assertEqual(studio.check_frames([6, 2, 2]), [2, 6])
        with self.assertRaises(ValueError):
            studio.check_frames(range(9))
        self.assertFalse(studio.growth({"objects": 1}, {"objects": 3}))
        self.assertEqual(studio.growth({"faces": 10000}, {"faces": 12600}), ["faces"])
        self.assertFalse(
            studio.growth({"system_gpu_used_peak_mib": None}, {"system_gpu_used_peak_mib": 450})
        )


class TempTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name)
        self.source = self.out / "sample.blend"
        self.source.write_bytes(b"test only")

    def frame(self, n, color="red", size=(10, 10)):
        path = self.out / f"{n:06d}.png"
        Image.new("RGB", size, color).save(path)
        return path


class FileTests(TempTest):
    def test_verified_log_compression(self):
        small = self.out / "small.log"
        small.write_bytes(b"readable")
        self.assertEqual(studio.compact_log(small), small)
        log = self.out / "render.log"
        content = b"frame completed\n" * 80000
        log.write_bytes(content)
        compressed = studio.compact_log(log)
        self.assertEqual(compressed.name, "render.log.gz")
        self.assertFalse(log.exists())
        self.assertEqual(gzip.decompress(compressed.read_bytes()), content)
        self.assertLess(compressed.stat().st_size, len(content))
        log.write_bytes(content * 2)
        self.assertEqual(studio.compact_log(log), log)
        self.assertEqual(log.read_bytes(), content * 2)
        self.assertEqual(gzip.decompress(compressed.read_bytes()), content)
        interrupted = self.out / "no-space.log"
        interrupted.write_bytes(content)
        with patch.object(studio.gzip, "open", side_effect=OSError("full")):
            self.assertEqual(studio.compact_log(interrupted), interrupted)
        self.assertEqual(interrupted.read_bytes(), content)

    def test_clip_progress_does_not_pollute_result(self):
        with redirect_stderr(StringIO()) as progress:
            studio.clip_progress(dict(rendered=[2, 3], reused=[1], requested=list(range(1, 10))))
        self.assertIn("3/9 frames verified (1 reused, 2 rendered)", progress.getvalue())

    def sample_report(self):
        folder = self.out / "screen #1"
        folder.mkdir()
        image = self.frame(1).rename(folder / "000001.png")
        studio.save(folder / "checksums.json", {"1": studio.digest(image)})
        report = self.out / "take.json"
        data = dict(status="ok", folder=str(folder), requested=[1], source=str(self.source),
                    inputs={str(self.source): studio.digest(self.source)}, audit=dict(fps=24))
        studio.save(report, data)
        return report, data, image

    def test_portable_viewer_respects_existing_files(self):
        report, data, image = self.sample_report()
        if sys.platform == "win32":
            data["source"] = data["source"].swapcase()
            data["inputs"] = {data["source"]: studio.digest(self.source)}
            studio.save(report, data)
        args = ["deliver", str(report), "--out", str(self.out), "--title", "灯 <&> #1"]
        with patch.object(studio, "blender_path", side_effect=AssertionError):
            first = studio.main(args)
        page = Path(first["page"])
        self.assertFalse(first["reused"])
        self.assertTrue(studio.main(args)["reused"])
        html = page.read_text(encoding="utf-8")
        self.assertIn("灯 &lt;&amp;&gt; #1", html)
        self.assertIn("screen%20%231/000001.png", html)
        self.assertNotIn(str(self.out), html)
        self.assertNotIn("<script", html)
        self.assertNotIn("<video", html)
        page.write_text("creator's edit")
        self.assertNotEqual(studio.main(args)["page"], first["page"])
        self.assertEqual(page.read_text(), "creator's edit")
        with self.assertRaisesRegex(ValueError, "poster"):
            studio.main(args + ["--poster", "9"])
        image.write_bytes(b"bad")
        with self.assertRaisesRegex(ValueError, "poster"):
            studio.main(args)
        self.source.write_bytes(b"manual edit")
        with self.assertRaisesRegex(ValueError, "file changed"):
            studio.main(args)

    def test_viewer_rejects_outside_and_wrong_movie(self):
        report, data, image = self.sample_report()
        args = ["deliver", str(report), "--out", str(self.out)]
        m = self.out / "test.mp4"
        m.write_bytes(b"old movie")
        data["movie"] = dict(file=str(m), sha256=studio.digest(m), audio=False)
        studio.save(report, data)
        m.write_bytes(b"manually changed")
        with self.assertRaisesRegex(ValueError, "Movie"):
            studio.main(args)
        with tempfile.TemporaryDirectory() as other:
            data["movie"]["file"] = str(Path(other) / "foreign.mp4")
            studio.save(report, data)
            with self.assertRaisesRegex(ValueError, "local project"):
                studio.main(args)
        data["status"] = "blocked"
        studio.save(report, data)
        with self.assertRaisesRegex(ValueError, "successful"):
            studio.main(args)
        self.assertFalse(list(self.out.glob("*.html")))

    def test_portable_blender_location_is_limited(self):
        names = ["blender-4.5.9-windows-x64", "blender-4.5.12-windows-x64",
                 "blender-4.5.99-windows-x64-copy", "blender-4.6.4-windows-x64"]
        for name in names:
            p = self.out / "Tools" / name / "blender.exe"
            p.parent.mkdir(parents=True)
            p.touch()
        self.assertEqual(resources.portable_blender([self.out]).parent.name, names[1])
        self.assertIsNone(resources.portable_blender([self.out / "missing"]))

    def test_cache_identity(self):
        img = self.frame(1)
        sha = studio.digest(img)
        self.assertTrue(studio.valid_png(img, sha))
        self.frame(1, "green")
        self.assertFalse(studio.valid_png(img, sha))
        img.write_bytes(img.read_bytes()[:18])
        self.assertFalse(studio.valid_png(img, studio.digest(img)))
        key = studio.key_for
        args = ({"x": "a"}, "4.5", "CPU", None)
        self.assertNotEqual(key(*args), key({"x": "b"}, *args[1:]))
        self.assertNotEqual(key(*args), key(*args[:2], "OPTIX", "123"))
        self.assertNotEqual(key(*args), key(*args, view="Reverse"))
        self.assertNotEqual(key(*args, view="Detail"), key(*args, view="Reverse"))

    def test_dependency_receipt(self):
        resource = self.out / "texture.png"
        resource.write_bytes(b"A")
        manifest = self.source.with_suffix(".deps.json")
        manifest.write_text(json.dumps([resource.name]))
        data = {"dependencies": []}
        first = studio.sources(self.source, data)
        resource.write_bytes(b"B")
        self.assertNotEqual(studio.sources(self.source, data), first)
        for invalid in ([], ["texture.png", "unknown"], ["."], [str(resource)], "bad", [False]):
            manifest.write_text(json.dumps(invalid))
            with self.assertRaises(ValueError):
                studio.sources(self.source, data)

    def test_workspace_does_not_overwrite(self):
        studio.init_workspace(self.out)
        target = self.out / "originals" / "first.txt"
        target.write_text("keep me")
        studio.init_workspace(self.out)
        self.assertEqual(target.read_text(), "keep me")

    def test_preflight_refuses_low_memory(self):
        state = dict(ram=32000, available=6790, disk=300000, system_disk=50000, gpu=None)
        with patch.object(studio, "snapshot", return_value=state), patch.object(
            studio, "execute"
        ) as worker:
            with redirect_stderr(StringIO()) as err, self.assertRaisesRegex(ValueError, "ram"):
                studio.process(None, self.source, self.out, [1])
        self.assertIn("Blocked report", err.getvalue())
        worker.assert_not_called()
        record = next(self.out.rglob("*Z.json"))
        self.assertEqual(json.loads(record.read_text(encoding="utf-8"))["status"], "blocked")
        author = self.out / "my scene.py"
        author.write_text("def build(): pass")
        with patch.object(studio, "snapshot", return_value=state), self.assertRaises(ValueError):
            studio.build(None, author, self.out, "CPU", [1])
        self.assertFalse((self.out / "shots").exists())

    def test_frame_ranges_and_corruption(self):
        self.frame(2)
        self.frame(3)
        self.frame(4).write_bytes(b"not a png")
        self.frame(5, "blue", size=(64, 32))
        report = review.run(["--sequence", str(self.out), "--start", "1", "--end", "7"])
        data = report["sequence"]
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(data["missing"], [[1, 1], [6, 7]])
        self.assertEqual(data["same_as_previous"], [[3, 3]])
        self.assertEqual(data["format_changes"], [[5, 5]])
        self.assertEqual(data["corrupt"], [[4, 4]])

    def test_repeated_frame_is_advisory(self):
        self.frame(1)
        self.frame(2)
        report = review.run(["--sequence", str(self.out), "--start", "1", "--end", "2"])
        self.assertEqual(report["status"], "review")

    def test_movie_delivery_expectations(self):
        data = dict(frames=100, video="h264", width=1920, height=1080, fps=24.0, audio=[])
        with patch.object(review, "check_movie", return_value=data):
            report = review.run(
                [
                    "--movie",
                    "sample.mp4",
                    "--expect-frames",
                    "120",
                    "--expect-size",
                    "1280",
                    "720",
                    "--expect-fps",
                    "25",
                    "--require-audio",
                ]
            )
        self.assertEqual(len(report["errors"]), 4)
        self.assertEqual(report["status"], "blocked")


class MotionTest(unittest.TestCase):
    @staticmethod
    def row(n, x=0, rotation=(1, 0, 0, 0), lens=30):
        return dict(frame=n, position=[x, 0, 0], rotation=list(rotation), lens=lens)

    def test_quaternion_sign_and_continuity(self):
        frames = [self.row(1), self.row(2, rotation=(-1, 0, 0, 0)), self.row(3, lens=40)]
        report = review.check_track(dict(fps=24, frames=frames))
        self.assertEqual(report["peaks"]["turn_deg_s"]["value"], 0)
        self.assertEqual(report["review_ranges"], {"lens_mm_s": [[3, 3]]})

    def test_peak_uses_raw_speed_not_rounded_number(self):
        frames = [
            self.row(24),
            self.row(25, 2.2486954 / 24),
            self.row(26, (2.2486954 + 2.2486982) / 24),
        ]
        result = review.check_track(dict(fps=24, frames=frames))
        self.assertEqual(result["peaks"]["speed_m_s"]["frame"], 26)
        self.assertEqual(result["review_ranges"]["speed_m_s"], [[25, 26]])

    def test_reject_gaps_and_malformed_motion(self):
        for row in [
            self.row(3),
            self.row(2, rotation=(0, 0, 0, 0)),
            self.row(2, float("nan")),
            self.row(2, lens=-1),
        ]:
            with self.assertRaises(ValueError):
                review.check_track(dict(fps=24, frames=[self.row(1), row]))


if __name__ == "__main__":
    unittest.main()
