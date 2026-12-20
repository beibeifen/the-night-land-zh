import json
import re
import sys
from pathlib import Path

PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
EN_DIR = PROJECT_DIR / "corpus" / "en"
ZH_CHUNKS_DIR = PROJECT_DIR / "corpus" / "zh_chunks"
MODERN_CHUNKS_DIR = PROJECT_DIR / "corpus" / "zh_modern_chunks"
ZH_DIR = PROJECT_DIR / "corpus" / "zh"
BOOK_DIR = PROJECT_DIR / "book"
BOOK_MODERN_DIR = PROJECT_DIR / "book" / "modern"
DOCS_DATA_DIR = PROJECT_DIR / "docs" / "data"

ZH_DIR.mkdir(parents=True, exist_ok=True)
BOOK_DIR.mkdir(parents=True, exist_ok=True)
BOOK_MODERN_DIR.mkdir(parents=True, exist_ok=True)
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

BANNED_ARCHAISMS_IN_MODERN = [
    "然则", "盖因", "皆因", "是以", "甫一", "溘然长逝", "孑然于世", "吾爱", "吾之佳人", "我辈"
]


def audit_prose(merged_paras: list[dict], has_modern: bool) -> list[str]:
    warnings = []
    for p in merged_paras:
        pid = p["id"]
        zh = p["zh"].strip()
        if not zh:
            warnings.append(f"[{pid}] EMPTY classical translation!")
        if re.search(r"[A-Za-z]{3,}\s+[A-Za-z]{3,}", zh):
            warnings.append(f"[{pid}] Classical contains untranslated English: {zh[:70]}")
        for bw in BANNED_BUZZWORDS:
            if bw in zh:
                warnings.append(f"[{pid}] Classical contains banned buzzword '{bw}'")

        if has_modern:
            zm = p.get("zh_modern", "").strip()
            if not zm:
                warnings.append(f"[{pid}] EMPTY modern Baihua translation!")
            if re.search(r"[A-Za-z]{3,}\s+[A-Za-z]{3,}", zm):
                warnings.append(f"[{pid}] Modern contains untranslated English: {zm[:70]}")
            for bw in BANNED_BUZZWORDS:
                if bw in zm:
                    warnings.append(f"[{pid}] Modern contains banned buzzword '{bw}'")
            for ar in BANNED_ARCHAISMS_IN_MODERN:
                if ar in zm:
                    warnings.append(f"[{pid}] Modern contains residual archaism '{ar}'")
    return warnings


def assemble_chapter(ch_num: int) -> dict:
    en_path = EN_DIR / f"chapter-{ch_num:02d}.json"
    en_doc = json.loads(en_path.read_text(encoding="utf-8"))
    en_paras = en_doc["paragraphs"]
    title_en = en_doc["title_en"]
    title_zh = CHAPTER_TITLES_ZH[ch_num]

    chunk_files = sorted(ZH_CHUNKS_DIR.glob(f"ch{ch_num:02d}_chunk*.json"))
    if not chunk_files:
        raise FileNotFoundError(f"No classical translated chunks found for chapter {ch_num:02d}")

    zh_map: dict[str, str] = {}
    all_notes: list[dict] = []
    for cf in chunk_files:
        cdata = json.loads(cf.read_text(encoding="utf-8"))
        for item in cdata.get("paragraphs", []):
            zh_map[item["id"]] = item["zh"].strip()
        for note in cdata.get("notes", []):
            if note.get("note"):
                all_notes.append(note)

    modern_files = sorted(MODERN_CHUNKS_DIR.glob(f"ch{ch_num:02d}_chunk*.json"))
    modern_map: dict[str, str] = {}
    for mf in modern_files:
        mdata = json.loads(mf.read_text(encoding="utf-8"))
        for item in mdata.get("paragraphs", []):
            modern_map[item["id"]] = item["zh_modern"].strip()

    expected_set = {p["id"] for p in en_paras}
    missing_ids = [p["id"] for p in en_paras if p["id"] not in zh_map]
    if missing_ids:
        raise ValueError(f"Ch {ch_num:02d} missing classical IDs: {missing_ids}")

    has_complete_modern = len(modern_map) >= len(en_paras) and all(
        p["id"] in modern_map for p in en_paras
    )

    merged_paras = []
    zh_char_count = 0
    modern_char_count = 0

    for idx, p in enumerate(en_paras):
        pid = p["id"]
        zh_text = zh_map[pid]
        zm_text = modern_map.get(pid, "")
        if idx == 0 and p["en"].strip().lower() == title_en.strip().lower():
            zh_text = title_zh
            if has_complete_modern:
                zm_text = title_zh
        zh_char_count += len(re.sub(r"\s+", "", zh_text))
        if has_complete_modern:
            modern_char_count += len(re.sub(r"\s+", "", zm_text))
        entry = {
            "id": pid,
            "en": p["en"],
            "zh": zh_text,
        }
        if has_complete_modern:
            entry["zh_modern"] = zm_text
        merged_paras.append(entry)

    warnings = audit_prose(merged_paras, has_complete_modern)

    out_doc = {
        "chapter": ch_num,
        "roman": en_doc.get("roman", str(ch_num)),
        "title_en": title_en,
        "title_zh": title_zh,
        "word_count_en": en_doc["word_count"],
        "char_count_zh": zh_char_count,
        "char_count_zh_modern": modern_char_count,
        "has_modern": has_complete_modern,
        "paragraph_count": len(merged_paras),
        "notes": all_notes,
        "paragraphs": merged_paras,
    }

    (ZH_DIR / f"chapter-{ch_num:02d}.json").write_text(
        json.dumps(out_doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DOCS_DATA_DIR / f"chapter-{ch_num:02d}.json").write_text(
        json.dumps(out_doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Classical Markdown
    md_lines = [f"# 第{ch_num}章　{title_zh}", f"*Chapter {ch_num}: {title_en}*", ""]
    for idx, mp in enumerate(merged_paras):
        if idx == 0 and mp["en"].strip().lower() == title_en.strip().lower():
            continue
        md_lines.append(mp["zh"])
        md_lines.append("")
    if all_notes:
        md_lines.extend(["---", "### 译注", ""])
        for n in all_notes:
            md_lines.append(f"- **{n.get('term', '')}**（`{n.get('para_id', '')}`）：{n.get('note', '')}")
        md_lines.append("")
    (BOOK_DIR / f"chapter-{ch_num:02d}.md").write_text("\n".join(md_lines), encoding="utf-8")

    # Modern Baihua Markdown
    if has_complete_modern:
        mod_lines = [f"# 第{ch_num}章　{title_zh}（现代白话版）", f"*Chapter {ch_num}: {title_en}*", ""]
        for idx, mp in enumerate(merged_paras):
            if idx == 0 and mp["en"].strip().lower() == title_en.strip().lower():
                continue
            mod_lines.append(mp["zh_modern"])
            mod_lines.append("")
        if all_notes:
            mod_lines.extend(["---", "### 译注", ""])
            for n in all_notes:
                mod_lines.append(f"- **{n.get('term', '')}**（`{n.get('para_id', '')}`）：{n.get('note', '')}")
            mod_lines.append("")
        (BOOK_MODERN_DIR / f"chapter-{ch_num:02d}.md").write_text("\n".join(mod_lines), encoding="utf-8")

    mod_tag = f" | Modern {modern_char_count:,} chars" if has_complete_modern else ""
    print(
        f"[OK] Ch {ch_num:02d} ({title_zh}): {len(merged_paras)} paras | "
        f"Classical {zh_char_count:,} chars{mod_tag} | {len(warnings)} warnings"
    )
    for w in warnings:
        print(f"   WARN: {w}")
    return out_doc


def update_web_manifest():
    manifest_en = json.loads((PROJECT_DIR / "corpus" / "manifest.json").read_text(encoding="utf-8"))
    completed_chapters = []
    total_zh_chars = 0
    total_modern_chars = 0
    translated_en_words = 0
    modern_chapters_count = 0

    for ch_meta in manifest_en["chapters"]:
        ch_num = ch_meta["chapter"]
        zh_path = ZH_DIR / f"chapter-{ch_num:02d}.json"
        has_zh = zh_path.exists()
        char_cnt = 0
        mod_cnt = 0
        has_mod = False
        note_cnt = 0
        if has_zh:
            zdoc = json.loads(zh_path.read_text(encoding="utf-8"))
            char_cnt = zdoc["char_count_zh"]
            mod_cnt = zdoc.get("char_count_zh_modern", 0)
            has_mod = bool(zdoc.get("has_modern", False))
            note_cnt = len(zdoc.get("notes", []))
            total_zh_chars += char_cnt
            total_modern_chars += mod_cnt
            translated_en_words += ch_meta["word_count"]
            if has_mod:
                modern_chapters_count += 1
        completed_chapters.append(
            {
                "chapter": ch_num,
                "roman": ch_meta["roman"],
                "title_en": ch_meta["title_en"],
                "title_zh": CHAPTER_TITLES_ZH[ch_num],
                "word_count_en": ch_meta["word_count"],
                "char_count_zh": char_cnt,
                "char_count_zh_modern": mod_cnt,
                "has_modern": has_mod,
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
        "total_chars_zh_modern": total_modern_chars,
        "modern_chapters_count": modern_chapters_count,
        "chapters": completed_chapters,
    }
    (DOCS_DATA_DIR / "manifest.json").write_text(
        json.dumps(web_manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def main():
    args = sys.argv[1:]
    if not args:
        chapters = sorted(
            {
                int(re.match(r"ch(\d+)_chunk", p.name).group(1))
                for p in ZH_CHUNKS_DIR.glob("ch*_chunk*.json")
            }
        )
    else:
        chapters = [int(a) for a in args]

    for ch in chapters:
        assemble_chapter(ch)
    update_web_manifest()


if __name__ == "__main__":
    main()
