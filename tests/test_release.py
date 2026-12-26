# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib
from html.parser import HTMLParser
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "tools"))
import check_release as guard


class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = []
        self.chapters = []
        self.skills = []
        self.cues = []
        self.proofs = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            self.ids.append(fields["id"])
        if "data-time" in fields:
            self.chapters.append(int(fields["data-time"]))
        if "data-skill" in fields:
            self.skills.append(fields["data-skill"])
        if "data-locate" in fields:
            (self.cues if tag == "button" else self.proofs).append(int(fields["data-locate"]))
        for key in ("src", "poster", "href", "data-later", "data-src", "data-compact"):
            if key in fields:
                self.links.append((tag, fields[key]))


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = Site()
        cls.page.feed((DOCS / "index.html").read_text(encoding="utf-8"))

    def test_local_site(self):
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))
        self.assertEqual(sorted(self.page.chapters), [0, 0, 45, 67, 138, 148, 163, 183])
        for tag, link in self.page.links:
            target = urlsplit(link)
            with self.subTest(link=link):
                if target.scheme:
                    self.assertEqual((tag, target.scheme), ("a", "https"))
                elif not target.path:
                    self.assertIn(target.fragment, self.page.ids)
                else:
                    self.assertFalse(target.netloc)
                    local = (DOCS / target.path).resolve()
                    self.assertTrue(local.is_relative_to(DOCS))
                    self.assertTrue(local.is_file())

    def test_readme_sections_are_unique(self):
        for name in ("README.md", "README.en.md"):
            with self.subTest(file=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(text.count("# AI Blender Studio · v"), 1)
                headings = re.findall(r"^## (.+)$", text, re.MULTILINE)
                self.assertEqual(len(headings), len(set(headings)))

    def test_short_films_and_their_comparisons(self):
        readmes = [(ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "README.en.md")]
        for film, length in (("tidepost", 168), ("lily", 72)):
            with self.subTest(film=film):
                page = Site()
                source = (DOCS / f"{film}.html").read_text(encoding="utf-8")
                page.feed(source)
                self.assertIn(("a", f"{film}.html"), self.page.links)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                self.assertEqual(page.proofs, list(guard.SHORTS[film]))
                self.assertEqual(len(set(page.cues)), 4)
                self.assertTrue(all(1 <= frame <= length for frame in page.cues + page.proofs))
                for current in (self.page, page):
                    self.assertIn(("video", f"media/{film}-av1.mp4"), current.links)
                    self.assertIn(("a", f"media/{film}.mp4"), current.links)
                for ext in ("mp4", "webp"):
                    asset = ("video", f"media/{film}.{ext}")
                    self.assertIn(asset, self.page.links)
                    self.assertIn(asset, page.links)
                expected = [f"media/{film}-{f:03d}-{side}.webp"
                            for f in page.proofs for side in ("a", "b")]
                # Deferred stills and the no-script fallback must show the same pair.
                for attribute in ("data-later", "src"):
                    images = re.findall(rf'<img [^>]*?{attribute}="(media/{film}-[^"]+)"', source)
                    self.assertEqual(images, expected)
                for tag, link in page.links:
                    url = urlsplit(link)
                    if url.scheme:
                        self.assertEqual((tag, url.scheme), ("a", "https"))
                    else:
                        self.assertFalse(url.netloc)
                        if url.path:
                            self.assertIn(f"docs/{url.path}", guard.EXPECTED)
                        if url.fragment:
                            ids = self.page.ids if url.path == "index.html" else page.ids
                            self.assertIn(url.fragment, ids)
                for text in readmes:
                    for asset in [*expected, f"media/{film}.webp", f"media/{film}.mp4"]:
                        self.assertIn(f"](docs/{asset})", text)
                    links = re.findall(rf"/{film}\.html(?:\?lang=en)?#([\w-]+)\)", text)
                    self.assertEqual(len(set(links)), 3)
                    self.assertTrue(set(links).issubset(page.ids))

    def test_document_links(self):
        for name in sorted(guard.EXPECTED):
            if not name.endswith(".md"):
                continue
            path = ROOT / name
            text = path.read_text(encoding="utf-8")
            for value in re.findall(r"\]\(([^)\s]+)\)", text):
                target = urlsplit(value)
                if not target.scheme and target.path:
                    with self.subTest(file=name, link=value):
                        dest = (path.parent / target.path).resolve()
                        self.assertTrue(dest.is_relative_to(ROOT))
                        self.assertIn(dest.relative_to(ROOT).as_posix(), guard.EXPECTED)
                        self.assertTrue(dest.is_file())

    def test_skill_entry_points(self):
        scripts = (DOCS / "install.js").read_text(encoding="utf-8")
        self.assertEqual(len(set(self.page.skills)), 3)
        for name in self.page.skills:
            base = ROOT / ".agents" / "skills" / name
            text = (base / "SKILL.md").read_text(encoding="utf-8")
            ui = (base / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {name}\ndescription: "))
            self.assertNotIn("TODO", text)
            self.assertIn("$" + name, ui)
            self.assertIn('"' + name + '":', scripts)

    def test_single_link_for_new_users(self):
        url = "https://github.com/ch1209498273/ai-blender-studio"
        website = (DOCS / "index.html").read_text(encoding="utf-8")
        for file, phrase in [("README.md", "帮我在当前项目安装这个技能"),
                             ("README.en.md", "Install this skill in my current project")]:
            words = phrase + " " + url
            self.assertIn(words, website)
            self.assertIn(words, (ROOT / file).read_text(encoding="utf-8"))
        self.assertLess(website.index('id="setup-copy"'), website.index('id="examples"'))

    @unittest.skipUnless(shutil.which("node"), "Install Node to check generated prompts")
    def test_project_prompts_use_the_selected_input(self):
        script = (DOCS / "install.js").read_text(encoding="utf-8") + """
        const assert = require('node:assert/strict');
        const cases = [
          ['ai-blender-studio', '只读检查', 'Audit my'],
          ['blender-shot-review', '我指定的相机', 'Review my'],
          ['historical-scene-research', '我提供的题材', 'Use my subject']
        ];
        for (const [id, cn, en] of cases) for (const english of [false,true]) {
          const setup = StudioInstall.prompt(id,english,false,'day',true);
          const ready = StudioInstall.prompt(id,english,true,'day',true);
          const demo = StudioInstall.prompt(id,english,true,'day',false);
          assert.ok(setup.includes(StudioInstall.url));
          assert.ok(setup.includes('.agents/skills/'+id+'/SKILL.md'));
          assert.ok(ready.startsWith('$'+id+' '));
          assert.ok(ready.includes(english?en:cn));
          assert.ok(!ready.includes('.zip') && !ready.includes('--look day'));
          assert.ok(setup.endsWith(ready.slice(id.length+2)));
          assert.notEqual(demo,ready);
        }
        """
        subprocess.run(["node", "-"], input=script.encode("utf-8"), cwd=ROOT, check=True)

    def test_online_entry(self):
        page = Site()
        html = (DOCS / "try.html").read_text(encoding="utf-8")
        page.feed(html)
        self.assertIn("connect-src 'none'", html)
        self.assertIn("form-action 'none'", html)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        for tag, link in page.links:
            url = urlsplit(link)
            if url.scheme:
                self.assertEqual((tag, url.scheme), ("a", "https"))
            elif url.path:
                self.assertTrue((DOCS / url.path).is_file())
        self.assertIn(("a", "try.html"), self.page.links)
        for page in [page, self.page]:
            self.assertTrue(
                any(
                    url.endswith("/releases/latest/download/ai-blender-studio-skills.zip")
                    for _, url in page.links
                )
            )

    def launch(self, *args, cwd=ROOT, blocked=False):
        run = subprocess.run(
            [sys.executable, "-B", "-S", *map(str, args)],
            cwd=cwd,
            capture_output=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertEqual(run.returncode != 0, blocked, run.stderr)
        return run.stdout

    def test_project_installer_and_first_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "我的 Project 01"
            dest.mkdir()
            cli = ROOT / "start.py"
            self.assertIn("33–43", self.launch(cli, "--example", cwd=dest))
            self.launch(cli, "--history", cwd=dest)
            sheet = dest / "runs/history/ledger.md"
            self.assertTrue(sheet.is_file())
            self.assertTrue((sheet.parent / "exercise.md").is_file())
            sheet.write_text("我的台账", encoding="utf-8")
            self.launch(cli, "--history", cwd=dest)
            self.assertEqual(sheet.read_text(encoding="utf-8"), "我的台账")
            self.assertIn("安装了 3", self.launch(cli, "--install", dest))
            self.assertIn("已有 3", self.launch(cli, "--install", dest))
            skills = dest / ".agents" / "skills"
            self.assertEqual({p.name for p in skills.iterdir()}, set(self.page.skills))
            self.assertTrue((skills / "historical-scene-research/references/exercise.md").is_file())
            report = self.launch(
                skills / "blender-shot-review/scripts/review.py", "--example", cwd=dest
            )
            cam = json.loads(report)["camera"]
            self.assertEqual(cam["review_ranges"]["turn_deg_s"], [[33, 43]])
            self.assertEqual(cam["peaks"]["turn_deg_s"]["frame"], 38)
            local = skills / "historical-scene-research/SKILL.md"
            local.write_text("edited", encoding="utf-8")
            self.launch(cli, "--install", dest, blocked=True)
            self.assertEqual(local.read_text(encoding="utf-8"), "edited")

    def test_parent_skills_not_duplicated_in_same_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, cli = Path(tmp), ROOT / "start.py"
            (root / ".git").mkdir()
            self.launch(cli, "--install", root, "--guide")
            child = root / "shots" / "lake"
            child.mkdir(parents=True)
            self.launch(cli, "--install", child, "--guide", blocked=True)
            self.assertEqual(list(child.iterdir()), [])
            (child / ".git").mkdir()
            self.assertIn("安装了 3", self.launch(cli, "--install", child, "--guide"))

    def test_guide_only_for_empty_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            cli = ROOT / "start.py"
            for state in ("new", "git", "existing", "instructions"):
                dest = Path(tmp) / state
                dest.mkdir()
                guide = dest / "AGENTS.md"
                if state == "git":
                    (dest / ".git").mkdir()
                if state == "existing":
                    (dest / "notes.md").write_text("original")
                if state == "instructions":
                    guide.write_text("keep my instructions")
                self.launch(cli, "--install", dest, "--guide")
                self.assertIn("已有 3", self.launch(cli, "--install", dest, "--guide"))
                if state in ("new", "git"):
                    self.assertIn(".agents/skills/ai-blender-studio/SKILL.md",
                                  guide.read_text(encoding="utf-8"))
                elif state == "existing":
                    self.assertFalse(guide.exists())
                else:
                    self.assertEqual(guide.read_text(), "keep my instructions")

    @unittest.skipUnless(shutil.which("node"), "Install Node to check the browser calculations")
    def test_web_and_cli_agree(self):
        script = """
        const tool = require('./docs/shot.js');
        const assert = require('node:assert/strict');
        const data = tool.sample(), shot=tool.motion(data);
        assert(!tool.motion(data,80).review.turn_deg_s);
        const tile={size:'64x64',digest:'a'};
        const seq=tool.sequence(new Map([[1,tile],[2,tile],[4,null]]),0,5);
        assert.deepEqual(seq.missing,[[0,0],[3,3],[5,5]]);
        assert.deepEqual(seq.same,[[2,2]]);
        assert.deepEqual(seq.broken,[[4,4]]);
        assert.throws(()=>tool.indexFrames([{name:'a1.png'},{name:'b001.png'}]));
        data.frames[1].frame+=1;
        assert.throws(()=>tool.motion(data));
        const smooth = tool.motion(tool.sample(true));
        assert(!smooth.review.turn_deg_s);
        console.log(JSON.stringify({peak:shot.peaks.turn_deg_s,review:shot.review,slow:smooth.peaks.turn_deg_s}));
        """
        web = json.loads(subprocess.check_output(["node", "-e", script], cwd=ROOT))
        cam = json.loads(
            self.launch(ROOT / ".agents/skills/blender-shot-review/scripts/review.py", "--example")
        )["camera"]
        self.assertEqual(web["review"]["turn_deg_s"], cam["review_ranges"]["turn_deg_s"])
        self.assertEqual(web["peak"]["frame"], cam["peaks"]["turn_deg_s"]["frame"])
        self.assertAlmostEqual(web["peak"]["value"], cam["peaks"]["turn_deg_s"]["value"], places=4)

        smooth = json.loads(
            self.launch(
                ROOT / ".agents/skills/blender-shot-review/scripts/review.py",
                "--example",
                "--eased",
            )
        )["camera"]
        self.assertLess(smooth["peaks"]["turn_deg_s"]["value"], 20)
        self.assertAlmostEqual(
            web["slow"]["value"], smooth["peaks"]["turn_deg_s"]["value"], places=4
        )

    @unittest.skipUnless(os.name == "nt", "Windows menu")
    def test_windows_launcher(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("Start-Windows.cmd", "start.py"):
                shutil.copy2(ROOT / name, root / name)
            shutil.copytree(ROOT / ".agents/skills", root / ".agents/skills")
            env = dict(os.environ)
            env.pop("PYTHONUTF8", None)
            proc = subprocess.run(
                ["cmd.exe", "/d", "/c", "Start-Windows.cmd"],
                input=b"1\r\n\r\n",
                cwd=root,
                capture_output=True,
                env=env,
                timeout=45,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(b"71.83", proc.stdout)
            self.assertIn(b"13.09", proc.stdout)

    def test_no_unlisted_media(self):
        hashes = json.loads((ROOT / "tools" / "showcase_sha256.json").read_text(encoding="utf-8"))
        self.assertEqual(set(hashes), guard.MEDIA)
        self.assertEqual({p.name for p in (DOCS / "media").iterdir()}, guard.MEDIA)
        for filename, code in hashes.items():
            with (DOCS / "media" / filename).open("rb") as f:
                self.assertEqual(hashlib.file_digest(f, "sha256").hexdigest(), code)

    def test_public_text_matches_guard(self):
        for rel in sorted(guard.EXPECTED):
            if rel.startswith("docs/media/"):
                continue
            with self.subTest(file=rel):
                self.assertNotRegex((ROOT / rel).read_text(encoding="utf-8"), guard.PRIVATE)

    def test_public_boundary(self):
        self.assertEqual(
            {n for n in guard.EXPECTED if n.endswith(".webm")}, {"docs/media/wuchang-360.webm"}
        )
        self.assertIn(("option", "media/wuchang-360.webm"), self.page.links)
        self.assertFalse(
            any(n.endswith((".blend", ".wav", ".exr", ".zip")) for n in guard.EXPECTED)
        )
        self.assertEqual(
            {n for n in guard.EXPECTED if n.endswith(".mp4")},
            {"docs/media/wuchang-1871.mp4", "docs/media/lantern-turn.mp4",
             "docs/media/tidepost.mp4", "docs/media/lily.mp4",
             "docs/media/tidepost-av1.mp4", "docs/media/lily-av1.mp4"},
        )
        self.assertRegex("D:" + "/" + "Users" + "/sample/note", guard.PRIVATE)
        self.assertRegex("ghp_" + "X" * 32, guard.PRIVATE)
        self.assertNotRegex("source: docs/media/steps.webp", guard.PRIVATE)


if __name__ == "__main__":
    unittest.main()
