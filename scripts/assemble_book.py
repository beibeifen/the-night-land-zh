import json
import re
import shutil
import sys
from pathlib import Path

PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
EN_DIR = PROJECT_DIR / "corpus" / "en"
MODERN_CHUNKS_DIR = PROJECT_DIR / "corpus" / "zh_modern_chunks"
OLD_NOTES_CHUNKS_DIR = PROJECT_DIR / "corpus" / "zh_chunks"
ZH_DIR = PROJECT_DIR / "corpus" / "zh"
BOOK_DIR = PROJECT_DIR / "book"
DOCS_DATA_DIR = PROJECT_DIR / "docs" / "data"

ZH_DIR.mkdir(parents=True, exist_ok=True)
BOOK_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DATA_DIR.mkdir(parents=True, exist_ok=True)

CHAPTER_TITLES_ZH = {
    1: "丽人米尔达斯",
    2: "最后堡垒",
    3: "寂夜幽召",
    4: "声息骤绝",
    5: "步入夜之地",
    6: "孤征之途",
    7: "夜之地",
    8: "下越万仞巨坡",
    9: "幽暗巨塔",
    10: "往昔少女",
    11: "归途",
    12: "幽峡下行",
    13: "循岸归行",
    14: "孤岛之上",
    15: "行经静默之屋",
    16: "死寂之境",
    17: "缱绻岁月",
}

BANNED_BUZZWORDS = [
    "模态", "维度", "机制", "物理攻击", "精神污染", "能量场", "系统", "模块", "参数", "交互", "扫描", "数据", "设置语音"
]


def audit_prose(merged_paras: list[dict]) -> list[str]:
    warnings = []
    for p in merged_paras:
        pid = p["id"]
        zh = p["zh"].strip()
        if not zh:
            warnings.append(f"[{pid}] EMPTY translation!")
        if re.search(r"[A-Za-z]{3,}\s+[A-Za-z]{3,}", zh):
            warnings.append(f"[{pid}] Contains untranslated English: {zh[:70]}")
        for bw in BANNED_BUZZWORDS:
            if bw in zh:
                warnings.append(f"[{pid}] Contains banned buzzword '{bw}'")
    return warnings


def assemble_chapter(ch_num: int) -> dict:
    en_path = EN_DIR / f"chapter-{ch_num:02d}.json"
    en_doc = json.loads(en_path.read_text(encoding="utf-8"))
    en_paras = en_doc["paragraphs"]
    title_en = en_doc["title_en"]
    title_zh = CHAPTER_TITLES_ZH[ch_num]

    modern_files = sorted(MODERN_CHUNKS_DIR.glob(f"ch{ch_num:02d}_chunk*.json"))
    zh_map: dict[str, str] = {}
    for mf in modern_files:
        mdata = json.loads(mf.read_text(encoding="utf-8"))
        for item in mdata.get("paragraphs", []):
            zh_map[item["id"]] = (item.get("zh_modern") or item.get("zh") or "").strip()

    all_notes: list[dict] = []
    for nf in sorted(OLD_NOTES_CHUNKS_DIR.glob(f"ch{ch_num:02d}_chunk*.json")):
        ndata = json.loads(nf.read_text(encoding="utf-8"))
        for note in ndata.get("notes", []):
            if note.get("note"):
                all_notes.append(note)

    missing_ids = [p["id"] for p in en_paras if p["id"] not in zh_map]
    if missing_ids:
        raise ValueError(f"Ch {ch_num:02d} missing paragraph IDs: {missing_ids}")

    merged_paras = []
    zh_char_count = 0
    for idx, p in enumerate(en_paras):
        pid = p["id"]
        zh_text = zh_map[pid]
        if idx == 0 and p["en"].strip().lower() == title_en.strip().lower():
            zh_text = title_zh
        zh_char_count += len(re.sub(r"\s+", "", zh_text))
        merged_paras.append({"id": pid, "en": p["en"], "zh": zh_text})

    warnings = audit_prose(merged_paras)

    out_doc = {
        "chapter": ch_num,
        "roman": en_doc.get("roman", str(ch_num)),
        "title_en": title_en,
        "title_zh": title_zh,
        "word_count_en": en_doc["word_count"],
        "char_count_zh": zh_char_count,
        "paragraph_count": len(merged_paras),
        "notes": all_notes,
        "paragraphs": merged_paras,
    }

    txt = json.dumps(out_doc, ensure_ascii=False, indent=2)
    (ZH_DIR / f"chapter-{ch_num:02d}.json").write_text(txt, encoding="utf-8")
    (DOCS_DATA_DIR / f"chapter-{ch_num:02d}.json").write_text(txt, encoding="utf-8")

    md_lines = [f"# 第{ch_num}章　{title_zh}", f"*Chapter {ch_num}: {title_en}*", ""]
    bi_lines = [f"# 第{ch_num}章　{title_zh} / Chapter {ch_num}: {title_en}", ""]
    for idx, mp in enumerate(merged_paras):
        if idx == 0 and mp["en"].strip().lower() == title_en.strip().lower():
            continue
        md_lines.extend([mp["zh"], ""])
        bi_lines.extend(["> " + mp["en"].replace("\n", "\n> "), "", mp["zh"], ""])

    if all_notes:
        md_lines.extend(["---", "### 译注", ""])
        for n in all_notes:
            md_lines.append(f"- **{n.get('term', '')}**（`{n.get('para_id', '')}`）：{n.get('note', '')}")
        md_lines.append("")

    (BOOK_DIR / f"chapter-{ch_num:02d}.md").write_text("\n".join(md_lines), encoding="utf-8")
    (BOOK_DIR / f"chapter-{ch_num:02d}-bilingual.md").write_text("\n".join(bi_lines), encoding="utf-8")

    print(
        f"[OK] Ch {ch_num:02d} ({title_zh}): {len(merged_paras)} paras | "
        f"ZH {zh_char_count:,} chars | {len(warnings)} warnings"
    )
    return out_doc


def update_web_manifest_and_volume():
    manifest_en = json.loads((PROJECT_DIR / "corpus" / "manifest.json").read_text(encoding="utf-8"))
    completed_chapters = []
    total_zh_chars = 0
    translated_en_words = 0

    for ch_meta in manifest_en["chapters"]:
        ch_num = ch_meta["chapter"]
        zh_path = ZH_DIR / f"chapter-{ch_num:02d}.json"
        has_zh = zh_path.exists()
        char_cnt = 0
        note_cnt = 0
        if has_zh:
            zdoc = json.loads(zh_path.read_text(encoding="utf-8"))
            char_cnt = zdoc["char_count_zh"]
            note_cnt = len(zdoc.get("notes", []))
            total_zh_chars += char_cnt
            translated_en_words += ch_meta["word_count"]
        completed_chapters.append(
            {
                "chapter": ch_num,
                "roman": ch_meta["roman"],
                "title_en": ch_meta["title_en"],
                "title_zh": CHAPTER_TITLES_ZH[ch_num],
                "word_count_en": ch_meta["word_count"],
                "char_count_zh": char_cnt,
                "paragraph_count": ch_meta["paragraph_count"],
                "note_count": note_cnt,
                "translated": has_zh,
            }
        )

    web_manifest = {
        "book_title_en": "The Night Land",
        "book_title_zh": "夜之地",
        "author_en": "William Hope Hodgson",
        "author_zh": "威廉·霍普·霍奇森",
        "published_year": 1912,
        "total_words_en": manifest_en["total_words"],
        "translated_words_en": translated_en_words,
        "total_chars_zh": total_zh_chars,
        "chapters": completed_chapters,
    }
    (DOCS_DATA_DIR / "manifest.json").write_text(
        json.dumps(web_manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Single-volume complete Chinese Markdown
    chs = sorted([p for p in BOOK_DIR.glob("chapter-*.md") if "bilingual" not in p.name])
    head = (
        f"# 《夜之地》（The Night Land）中文全译本\n\n"
        f"**著者**：〔英〕威廉·霍普·霍奇森（William Hope Hodgson，1912）  \n"
        f"**底本**：Standard Ebooks (CC0 Public Domain) · 全书 17 章 · 2,288 自然段 · {total_zh_chars:,} 字\n\n---\n\n"
    )
    (BOOK_DIR / "THE_NIGHT_LAND_COMPLETE_ZH.md").write_text(
        head + "\n\n---\n\n".join(p.read_text(encoding="utf-8") for p in chs),
        encoding="utf-8",
    )

    # Remove old dual-edition leftovers if present
    if (BOOK_DIR / "modern").exists():
        shutil.rmtree(BOOK_DIR / "modern")
    for extra in [
        BOOK_DIR / "THE_NIGHT_LAND_COMPLETE_ZH_MODERN.md",
        PROJECT_DIR / "docs" / "downloads" / "the-night-land-zh-modern.epub",
    ]:
        if extra.exists():
            extra.unlink()
    mod_guide = PROJECT_DIR / "docs_spec" / "MODERN_STYLE_GUIDE.md"
    if mod_guide.exists():
        shutil.move(str(mod_guide), str(PROJECT_DIR / "docs_spec" / "STYLE_GUIDE.md"))


def main():
    args = sys.argv[1:]
    chapters = [int(a) for a in args] if args else list(range(1, 18))
    for ch in chapters:
        assemble_chapter(ch)
    update_web_manifest_and_volume()


if __name__ == "__main__":
    main()
