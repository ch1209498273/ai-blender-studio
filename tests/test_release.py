# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib
from html.parser import HTMLParser
import json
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

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            self.ids.append(fields["id"])
        if "data-time" in fields:
            self.chapters.append(int(fields["data-time"]))
        if "data-skill" in fields:
            self.skills.append(fields["data-skill"])
        for key in ("src", "poster", "href"):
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
        scripts = (DOCS / "studio.js").read_text(encoding="utf-8")
        self.assertEqual(len(set(self.page.skills)), 3)
        for name in self.page.skills:
            base = ROOT / ".agents" / "skills" / name
            text = (base / "SKILL.md").read_text(encoding="utf-8")
            ui = (base / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {name}\ndescription: "))
            self.assertNotIn("TODO", text)
            self.assertIn("$" + name, ui)
            self.assertIn('"' + name + '":', scripts)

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
        self.assertFalse(
            any(n.endswith((".blend", ".wav", ".exr", ".zip")) for n in guard.EXPECTED)
        )
        self.assertEqual(
            [n for n in guard.EXPECTED if n.endswith(".mp4")], ["docs/media/wuchang-1871.mp4"]
        )
        self.assertRegex("D:" + "/" + "Users" + "/sample/note", guard.PRIVATE)
        self.assertRegex("ghp_" + "X" * 32, guard.PRIVATE)
        self.assertNotRegex("source: docs/media/steps.webp", guard.PRIVATE)


if __name__ == "__main__":
    unittest.main()
