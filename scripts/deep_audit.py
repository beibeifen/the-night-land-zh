import json
import re
from pathlib import Path

PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
EN_DIR = PROJECT_DIR / "corpus" / "en"
ZH_DIR = PROJECT_DIR / "corpus" / "zh"

FORBIDDEN_TERMS = [
    "模态", "维度", "机制", "系统", "模块", "能量场", "精神污染", "物理攻击",
    "参数", "交互", "扫描", "数据", "设置语音", "我自己的女仆", "我的吾爱", "地球电流",
    "埃斯沃普思",
]

FORBIDDEN_IN_MODERN = [
    "然则", "盖因", "皆因", "是以", "甫一", "溘然长逝", "孑然于世", "吾爱", "吾之佳人", "我辈",
    "瞧瞧", "巴不得呢", "压根儿", "一文一武",
]

PROPER_CHECKS = [
    (r"\bMirdath\b", ["米尔达斯"]),
    (r"\bNaani\b", ["娜安妮"]),
    (r"\bMonstruwacan", ["蒙斯特鲁瓦坎", "观测师"]),
    (r"\bHouse of Silence\b", ["静默之屋"]),
    (r"\bEarth-Current\b", ["地脉灵流", "地脉"]),
    (r"\bDiskos\b", ["旋刃轮盘", "轮盘", "旋刃"]),
    (r"\bMaster-Word\b", ["真言密咒"]),
    (r"\bNight-Hearing\b", ["夜听灵觉"]),
    (r"\bAiswaufus\b", ["艾斯沃普思"]),
]


def main():
    en_files = sorted(EN_DIR.glob("chapter-*.json"))
    total_en_words = 0
    total_zh_chars = 0
    total_modern_chars = 0
    total_paras = 0
    modern_chapters = 0
    issues = []

    for ef in en_files:
        ch_num = int(re.search(r"(\d+)", ef.stem).group(1))
        zf = ZH_DIR / ef.name
        if not zf.exists():
            issues.append(f"MISSING CHAPTER FILE: {zf.name}")
            continue

        edoc = json.loads(ef.read_text(encoding="utf-8"))
        zdoc = json.loads(zf.read_text(encoding="utf-8"))

        eparas = edoc["paragraphs"]
        zparas = zdoc["paragraphs"]
        if len(eparas) != len(zparas):
            issues.append(f"Ch {ch_num:02d} paragraph count mismatch: EN={len(eparas)} vs ZH={len(zparas)}")

        total_en_words += edoc["word_count"]
        total_zh_chars += zdoc["char_count_zh"]
        total_modern_chars += zdoc.get("char_count_zh_modern", 0)
        total_paras += len(zparas)
        has_mod = bool(zdoc.get("has_modern"))
        if has_mod:
            modern_chapters += 1
        else:
            issues.append(f"Ch {ch_num:02d} missing complete zh_modern edition")

        for ep, zp in zip(eparas, zparas):
            pid = ep["id"]
            if pid != zp["id"]:
                issues.append(f"[{pid}] ID order mismatch: got {zp['id']}")
            en_txt = ep["en"]
            zh_txt = zp["zh"].strip()
            zm_txt = zp.get("zh_modern", "").strip()

            for label, txt in (("Classical", zh_txt), ("Modern", zm_txt)):
                if label == "Modern" and not has_mod:
                    continue
                if not txt:
                    issues.append(f"[{pid}] ({label}) Empty Chinese paragraph")
                    continue
                ascii_matches = re.findall(r"[A-Za-z]{2,}", txt)
                if ascii_matches:
                    issues.append(f"[{pid}] ({label}) Stray ASCII letters: {ascii_matches} -> {txt[:70]}")
                for ft in FORBIDDEN_TERMS:
                    if ft in txt:
                        issues.append(f"[{pid}] ({label}) Forbidden term '{ft}' -> {txt[:70]}")
                for pat, allowed_zh in PROPER_CHECKS:
                    if re.search(pat, en_txt):
                        if not any(a in txt for a in allowed_zh):
                            issues.append(f"[{pid}] ({label}) Proper noun /{pat}/ missing {allowed_zh} -> {txt[:80]}")

            if has_mod:
                for fm in FORBIDDEN_IN_MODERN:
                    if fm in zm_txt:
                        issues.append(f"[{pid}] (Modern) Forbidden archaism/slang '{fm}' -> {zm_txt[:70]}")

    print("=" * 74)
    print(f"DUAL-EDITION FULL-BOOK AUDIT: {len(en_files)} classical chs + {modern_chapters} modern chs | {total_paras:,} paras/ed")
    print(f"English words: {total_en_words:,}")
    print(f"Classical Epic chars: {total_zh_chars:,} | Modern Literary Baihua chars: {total_modern_chars:,}")
    print(f"Combined Chinese chars: {total_zh_chars + total_modern_chars:,}")
    print(f"Total issues flagged: {len(issues)}")
    print("=" * 74)
    for item in issues[:60]:
        print(" -", item)
    if len(issues) > 60:
        print(f" ... and {len(issues) - 60} more.")


if __name__ == "__main__":
    main()
