# SPDX-License-Identifier: GPL-3.0-or-later
"""Create a project-local viewing page. No network, no Blender, no media copies."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote

STYLE = """
:root{color-scheme:dark;font:16px/1.65 system-ui,"Microsoft YaHei",sans-serif;color:#fff6e2}
body{background:#0e1e26;margin:auto;max-width:1100px;padding:24px 5vw 50px}
header,.actions,footer{display:flex;align-items:center;flex-wrap:wrap;gap:14px 24px}
header,footer{justify-content:space-between;color:#b4cacf;font-size:14px}
header{padding-bottom:16px;border-bottom:1px solid #34505a}
h1{font-size:clamp(28px,4vw,48px);line-height:1.25;margin:28px 0 18px;overflow-wrap:anywhere}
a{color:#98e0d2;text-underline-offset:4px}
a:focus-visible{outline:3px solid #ffcf95;outline-offset:4px}
img,video{display:block;max-height:62vh;width:100%;object-fit:contain;background:#061217;border-radius:8px}
.actions{padding:22px 0}
.actions a:first-child{background:#ffd39c;padding:9px 20px;border-radius:30px;color:#17282a;text-decoration:none;font-weight:600}
footer{border-top:1px solid #34505a;padding-top:16px}
p{margin:0;overflow-wrap:anywhere}
small{color:#b4cacf}
"""


def local(path, base, suffix):
    p = Path(path)
    if p.suffix.lower() != suffix or not p.is_relative_to(base):
        raise ValueError("Use a local project and run deliver inside its top folder.")
    resolved = p.resolve(strict=True)
    if not resolved.is_relative_to(base) or not resolved.is_file() or resolved.suffix.lower() != suffix:
        raise ValueError("Expected a regular file inside this project.")
    return resolved


def deliver(path, base, title, frame, digest, valid_png):
    """Only link files from an actual, matching build or clip report."""
    base = base.resolve(strict=True)
    if base == Path(base.anchor) or base == Path.home():
        raise ValueError("Choose a project directory, not a drive root or home directory.")
    if not path.is_absolute():
        path = Path.cwd() / path
    report = local(path, base, ".json")
    data = json.loads(report.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("status") not in ("ok", "review") or not data.get("folder"):
        raise ValueError("Use the report file from a successful build, preview or clip.")
    src = local(data["source"], base, ".blend")
    # Resolving an existing Windows path may restore the original directory case.
    if digest(src) != data["inputs"].get(data["source"]):
        raise ValueError("The Blender file changed. Make a matching preview first.")
    frames = data["requested"]
    if frame is None:
        frame = frames[len(frames)//2]
    if frame not in frames:
        raise ValueError("Choose a poster frame from this preview.")
    folder = Path(data["folder"])
    sums = local(folder / "checksums.json", base, ".json")
    image = local(folder / f"{frame:06d}.png", base, ".png")
    recorded = json.loads(sums.read_text(encoding="utf-8")).get(str(frame))
    if not valid_png(image, recorded):
        raise ValueError("The poster is missing or changed. Repair the preview first.")
    title = (title or src.stem).strip()
    if not 1 <= len(title) <= 88:
        raise ValueError("Use a project title between 1 and 88 characters.")
    label = escape(title)
    stem = "观看 · " + re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).rstrip(". ")
    def href(file):
        return quote(file.relative_to(base).as_posix())

    img = f'<img src="{href(image)}" alt="{label} · F{frame}">'
    links = [f'<a href="{href(src)}">可编辑工程 .blend</a>']
    description = f"实渲静帧 · F{frame}"
    if data.get("movie"):
        movie = local(data["movie"]["file"], base, ".mp4")
        if digest(movie) != data["movie"]["sha256"]:
            raise ValueError("Movie does not match its report. Check the file before delivery.")
        img = (f'<video controls playsinline preload="metadata" poster="{href(image)}" '
               f'src="{href(movie)}"></video>')
        description = (f'样片 · {len(frames)} 帧 · {float(data["audit"]["fps"]):.6g} fps'
                       + ("" if data["movie"]["audio"] else " · 无声"))
        links.append(f'<a href="{href(movie)}">直接打开 MP4</a>')
    links.append(f'<a href="{href(image)}">查看静帧 F{frame}</a>')
    notes = src.parent / "REVIEW.md"
    if notes.is_file() and (src.parent / "build.py").is_file():
        links.append(f'<a href="{href(local(notes, base, ".md"))}">审片记录</a>')
    rel = escape(src.relative_to(base).as_posix())
    page = f"""<!doctype html>
<html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' file:; media-src 'self' file:; base-uri 'none'; form-action 'none'">
<title>{label} · AI Blender Studio</title><style>{STYLE}</style></head>
<body><header><strong>AI Blender Studio</strong><span>{description}</span></header>
<main><h1>{label}</h1>{img}<div class="actions">{' '.join(links)}</div>
<footer><p>工程位置　{rel}</p><small>本地预览。请把本页和项目文件一起保留。</small></footer>
</main></body></html>
""".encode("utf-8")
    for i in range(1, 1001):
        name = stem if i == 1 else f"{stem} ({i})"
        dest = base / (name + ".html")
        try:
            with dest.open("xb") as stream:
                stream.write(page)
            return dict(page=str(dest), poster=str(image), reused=False)
        except FileExistsError:
            if dest.is_file() and dest.resolve() == dest and dest.stat().st_size == len(page):
                if dest.read_bytes() == page:
                    return dict(page=str(dest), poster=str(image), reused=True)
    raise ValueError("Select a different title. Existing pages were preserved.")
