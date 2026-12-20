import html
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
ZH_DIR = PROJECT_DIR / "corpus" / "zh"
DOWNLOADS_DIR = PROJECT_DIR / "docs" / "downloads"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

BOOK_UUIDS = {
    "classical": "urn:uuid:7b91e4a0-8f42-4d3a-9c61-191204180001",
    "bilingual": "urn:uuid:7b91e4a0-8f42-4d3a-9c61-191204180002",
    "modern": "urn:uuid:7b91e4a0-8f42-4d3a-9c61-191204180003",
}

EPUB_CSS = """@charset "UTF-8";
body {
  font-family: "Songti SC", "Noto Serif CJK SC", "Source Han Serif SC", "SimSun", Georgia, serif;
  line-height: 1.88;
  color: #1c1917;
  margin: 0;
  padding: 4% 6%;
  text-align: justify;
}
h1.book-title {
  font-size: 2.1em;
  text-align: center;
  letter-spacing: 0.14em;
  margin-top: 22%;
  margin-bottom: 0.3em;
}
p.book-subtitle {
  text-align: center;
  font-size: 1.02em;
  color: #57534e;
  letter-spacing: 0.08em;
  margin-bottom: 2em;
}
p.book-author {
  text-align: center;
  font-size: 1.05em;
  margin-top: 2.5em;
}
.chapter-header {
  margin-top: 10%;
  margin-bottom: 2.4em;
  text-align: center;
  border-bottom: 1px solid #d6d3d1;
  padding-bottom: 1.4em;
}
.chapter-num {
  display: block;
  font-size: 0.85em;
  letter-spacing: 0.22em;
  color: #78716c;
  text-transform: uppercase;
  margin-bottom: 0.5em;
}
.chapter-title-zh {
  display: block;
  font-size: 1.65em;
  font-weight: bold;
  letter-spacing: 0.1em;
  margin-bottom: 0.3em;
}
.chapter-title-en {
  display: block;
  font-family: Georgia, "Times New Roman", serif;
  font-style: italic;
  font-size: 0.95em;
  color: #78716c;
}
p.para-zh {
  text-indent: 2em;
  margin: 0.65em 0;
}
blockquote.epigraph-zh {
  margin: 1.6em 1.5em;
  padding-left: 1em;
  border-left: 2px solid #a8a29e;
  font-style: italic;
  color: #44403c;
}
.bi-pair {
  margin: 1.25em 0;
  padding-bottom: 0.9em;
  border-bottom: 1px dashed #e7e5e4;
}
p.para-en {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 0.88em;
  line-height: 1.62;
  color: #57534e;
  margin: 0 0 0.45em 0;
  text-indent: 0;
}
.notes-section {
  margin-top: 2.8em;
  padding-top: 1.2em;
  border-top: 1px solid #d6d3d1;
  font-size: 0.88em;
  color: #44403c;
}
.notes-section h3 {
  font-size: 1.05em;
  letter-spacing: 0.1em;
  margin-bottom: 0.7em;
}
.notes-section li {
  margin-bottom: 0.45em;
}
"""


def make_cover_svg(subtitle_zh: str) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1800" width="1200" height="1800">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#07080c"/>
      <stop offset="58%" stop-color="#10131c"/>
      <stop offset="100%" stop-color="#191213"/>
    </linearGradient>
    <radialGradient id="earthGlow" cx="50%" cy="76%" r="36%">
      <stop offset="0%" stop-color="#d97706" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="#991b1b" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#07080c" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f5d78e"/>
      <stop offset="50%" stop-color="#c99b49"/>
      <stop offset="100%" stop-color="#8c6323"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="1800" fill="url(#bg)"/>
  <rect width="1200" height="1800" fill="url(#earthGlow)"/>
  <rect x="64" y="64" width="1072" height="1672" fill="none" stroke="url(#gold)" stroke-width="2" opacity="0.65"/>
  <rect x="82" y="82" width="1036" height="1636" fill="none" stroke="url(#gold)" stroke-width="0.9" opacity="0.38"/>
  <polygon points="600,690 280,1440 920,1440" fill="#0b0d13" stroke="url(#gold)" stroke-width="2.2" opacity="0.92"/>
  <line x1="600" y1="690" x2="600" y2="1440" stroke="url(#gold)" stroke-width="1" opacity="0.4"/>
  <ellipse cx="600" cy="1445" rx="430" ry="44" fill="none" stroke="#60a5fa" stroke-width="2" opacity="0.55"/>
  <ellipse cx="600" cy="1445" rx="470" ry="54" fill="none" stroke="#f59e0b" stroke-width="1" opacity="0.35"/>
  <circle cx="600" cy="686" r="6" fill="#fde68a"/>
  <circle cx="600" cy="686" r="26" fill="none" stroke="#fde68a" stroke-width="1" opacity="0.45"/>
  <text x="600" y="250" text-anchor="middle" fill="#a8a29e" font-family="Georgia, serif" font-size="24" letter-spacing="10">WILLIAM HOPE HODGSON · 1912</text>
  <text x="600" y="420" text-anchor="middle" fill="url(#gold)" font-family="Songti SC, Noto Serif CJK SC, SimSun, serif" font-size="118" font-weight="bold" letter-spacing="28">夜之地</text>
  <text x="600" y="510" text-anchor="middle" fill="#e7e5e4" font-family="Georgia, serif" font-size="36" letter-spacing="14">THE NIGHT LAND</text>
  <text x="600" y="1600" text-anchor="middle" fill="#d6d3d1" font-family="Songti SC, Noto Serif CJK SC, serif" font-size="28" letter-spacing="8">{html.escape(subtitle_zh)}</text>
</svg>
"""


def format_inline_markup(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = escaped.replace("\n", "<br/>")
    return escaped


def render_chapter_xhtml(doc: dict, edition: str) -> str:
    ch = doc["chapter"]
    title_zh = html.escape(doc["title_zh"])
    title_en = html.escape(doc["title_en"])
    paras = doc["paragraphs"]
    notes = doc.get("notes", [])

    body_parts = [
        '<section class="chapter">',
        '  <header class="chapter-header">',
        f'    <span class="chapter-num">Chapter {ch:02d} · 第 {ch} 章</span>',
        f'    <span class="chapter-title-zh">{title_zh}</span>',
        f'    <span class="chapter-title-en">{title_en}</span>',
        "  </header>",
    ]

    for idx, p in enumerate(paras):
        if idx == 0 and p["en"].strip().lower() == doc["title_en"].strip().lower():
            continue
        target_zh = (
            p.get("zh_modern") or p["zh"]
            if edition in ("modern", "bilingual")
            else p["zh"]
        )
        is_poem = ("\n\n" in p["en"] and len(p["en"].splitlines()) >= 6) or target_zh.count("\n") >= 4
        if not is_poem and "\n\n" in target_zh:
            sub_segments = [format_inline_markup(seg.strip()) for seg in re.split(r"\n{2,}", target_zh) if seg.strip()]
        else:
            sub_segments = None
        zh_html = format_inline_markup(target_zh)
        if edition == "bilingual":
            en_html = format_inline_markup(p["en"])
            body_parts.append('  <div class="bi-pair">')
            body_parts.append(f'    <p class="para-en">{en_html}</p>')
            if is_poem:
                body_parts.append(f'    <blockquote class="epigraph-zh">{zh_html}</blockquote>')
            elif sub_segments:
                for seg_html in sub_segments:
                    body_parts.append(f'    <p class="para-zh">{seg_html}</p>')
            else:
                body_parts.append(f'    <p class="para-zh">{zh_html}</p>')
            body_parts.append("  </div>")
        else:
            if is_poem:
                body_parts.append(f'  <blockquote class="epigraph-zh">{zh_html}</blockquote>')
            elif sub_segments:
                for seg_html in sub_segments:
                    body_parts.append(f'  <p class="para-zh">{seg_html}</p>')
            else:
                body_parts.append(f'  <p class="para-zh">{zh_html}</p>')

    if notes:
        body_parts.append('  <aside class="notes-section">')
        body_parts.append("    <h3>本章译注</h3>")
        body_parts.append("    <ul>")
        for n in notes:
            term = html.escape(str(n.get("term", "")))
            note_txt = html.escape(str(n.get("note", "")))
            body_parts.append(f"      <li><strong>{term}</strong>：{note_txt}</li>")
        body_parts.append("    </ul>")
        body_parts.append("  </aside>")

    body_parts.append("</section>")
    inner = "\n".join(body_parts)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN" lang="zh-CN">
<head>
  <meta charset="UTF-8"/>
  <title>第{ch}章 {title_zh}</title>
  <link rel="stylesheet" type="text/css" href="../styles/book.css"/>
</head>
<body>
{inner}
</body>
</html>
"""


def build_epub_package(chapters: list[dict], out_path: Path, edition: str, edition_label: str):
    book_uuid = BOOK_UUIDS[edition]
    book_title = f"夜之地（{edition_label}）"
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr(
            "META-INF/container.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
""",
        )
        zf.writestr("OEBPS/styles/book.css", EPUB_CSS)
        zf.writestr("OEBPS/images/cover.svg", make_cover_svg(edition_label))
        zf.writestr(
            "OEBPS/text/cover.xhtml",
            """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN">
<head><meta charset="UTF-8"/><title>封面</title><style>body{margin:0;padding:0;text-align:center;background:#07080c;}img{max-width:100%;max-height:100vh;}</style></head>
<body><img src="../images/cover.svg" alt="夜之地 The Night Land"/></body>
</html>
""",
        )

        total_chars = sum(
            c.get("char_count_zh_modern") or c["char_count_zh"]
            if edition == "modern"
            else c["char_count_zh"]
            for c in chapters
        )
        total_words = sum(c["word_count_en"] for c in chapters)
        zf.writestr(
            "OEBPS/text/titlepage.xhtml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh-CN">
<head><meta charset="UTF-8"/><title>{html.escape(book_title)}</title><link rel="stylesheet" type="text/css" href="../styles/book.css"/></head>
<body>
  <h1 class="book-title">夜 之 地</h1>
  <p class="book-subtitle">THE NIGHT LAND (1912) · {html.escape(edition_label)}</p>
  <p class="book-author">〔英〕威廉·霍普·霍奇森（William Hope Hodgson） 著</p>
  <p class="book-subtitle" style="margin-top:3em;font-size:0.88em;">收录 {len(chapters)} 章 · 英文原著 {total_words:,} 词 · 中文 {total_chars:,} 字<br/>基于 Standard Ebooks (CC0 Public Domain) 权威底本双审精译</p>
</body>
</html>
""",
        )

        manifest_items = [
            '<item id="css" href="styles/book.css" media-type="text/css"/>',
            '<item id="cover-img" href="images/cover.svg" media-type="image/svg+xml" properties="cover-image"/>',
            '<item id="cover" href="text/cover.xhtml" media-type="application/xhtml+xml"/>',
            '<item id="titlepage" href="text/titlepage.xhtml" media-type="application/xhtml+xml"/>',
            '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        ]
        spine_items = [
            '<itemref idref="cover"/>',
            '<itemref idref="titlepage"/>',
            '<itemref idref="nav"/>',
        ]
        nav_links = []

        for cdoc in chapters:
            ch = cdoc["chapter"]
            fname = f"chapter-{ch:02d}.xhtml"
            item_id = f"ch{ch:02d}"
            zf.writestr(f"OEBPS/text/{fname}", render_chapter_xhtml(cdoc, edition=edition))
            manifest_items.append(
                f'<item id="{item_id}" href="text/{fname}" media-type="application/xhtml+xml"/>'
            )
            spine_items.append(f'<itemref idref="{item_id}"/>')
            nav_links.append(
                f'      <li><a href="text/{fname}">第 {ch} 章　{html.escape(cdoc["title_zh"])}（{html.escape(cdoc["title_en"])}）</a></li>'
            )

        zf.writestr(
            "OEBPS/nav.xhtml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="zh-CN">
<head><meta charset="UTF-8"/><title>目录</title><link rel="stylesheet" type="text/css" href="styles/book.css"/></head>
<body>
  <nav epub:type="toc" id="toc">
    <h2>目 录</h2>
    <ol>
{chr(10).join(nav_links)}
    </ol>
  </nav>
</body>
</html>
""",
        )

        zf.writestr(
            "OEBPS/content.opf",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" xml:lang="zh-CN">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="pub-id">{book_uuid}</dc:identifier>
    <dc:title>{html.escape(book_title)}</dc:title>
    <dc:creator>William Hope Hodgson（威廉·霍普·霍奇森）</dc:creator>
    <dc:language>zh-CN</dc:language>
    <dc:rights>Public Domain / CC0 1.0</dc:rights>
    <dc:description>威廉·霍普·霍奇森 1912 年宇宙恐怖与垂死地球开山巨著《夜之地》（The Night Land）中文文学精校译本（{html.escape(edition_label)}）。</dc:description>
    <meta property="dcterms:modified">{now_iso}</meta>
  </metadata>
  <manifest>
    {chr(10) + "    ".join(manifest_items)}
  </manifest>
  <spine>
    {chr(10) + "    ".join(spine_items)}
  </spine>
</package>
""",
        )

    print(f"[EPUB OK] {out_path.name} ({out_path.stat().st_size:,} bytes, {len(chapters)} chapters)")


def main():
    ch_files = sorted(ZH_DIR.glob("chapter-*.json"))
    chapters = [json.loads(p.read_text(encoding="utf-8")) for p in ch_files]
    build_epub_package(chapters, DOWNLOADS_DIR / "the-night-land-zh.epub", "classical", "古雅史诗珍藏全译本")
    build_epub_package(chapters, DOWNLOADS_DIR / "the-night-land-bilingual.epub", "bilingual", "中英双语平行珍藏版")
    modern_ready = [c for c in chapters if c.get("has_modern")]
    if modern_ready:
        build_epub_package(modern_ready, DOWNLOADS_DIR / "the-night-land-zh-modern.epub", "modern", "现代流畅白话全译本")


if __name__ == "__main__":
    main()
