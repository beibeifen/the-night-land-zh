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
    total_paras = 0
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
        total_paras += len(zparas)

        for ep, zp in zip(eparas, zparas):
            pid = ep["id"]
            if pid != zp["id"]:
                issues.append(f"[{pid}] ID order mismatch: got {zp['id']}")
            en_txt = ep["en"]
            zh_txt = zp["zh"].strip()

            if not zh_txt:
                issues.append(f"[{pid}] Empty Chinese paragraph")

            # Check stray ASCII words in Chinese
            ascii_matches = re.findall(r"[A-Za-z]{2,}", zh_txt)
            if ascii_matches:
                issues.append(f"[{pid}] Stray ASCII letters in ZH: {ascii_matches} -> {zh_txt[:70]}")

            # Check forbidden terms
            for ft in FORBIDDEN_TERMS:
                if ft in zh_txt:
                    issues.append(f"[{pid}] Forbidden term '{ft}' found in: {zh_txt[:80]}")

            # Check clumsy translationese patterns
            if re.search(r"一个[^，。；！？]{1,6}的和[^，。；！？]{1,6}的", zh_txt):
                issues.append(f"[{pid}] Clumsy '一个...的和...的' pattern: {zh_txt[:80]}")

            # Check proper noun presence
            for pat, allowed_zh in PROPER_CHECKS:
                if re.search(pat, en_txt):
                    if not any(a in zh_txt for a in allowed_zh):
                        issues.append(f"[{pid}] Proper noun /{pat}/ missing canonical ZH {allowed_zh}: {zh_txt[:90]}")

    print("=" * 72)
    print(f"FULL-BOOK AUDIT SUMMARY: {len(en_files)} chapters | {total_paras:,} paragraphs")
    print(f"English words: {total_en_words:,} | Chinese characters: {total_zh_chars:,}")
    print(f"Total issues flagged: {len(issues)}")
    print("=" * 72)
    for item in issues[:60]:
        print(" -", item)
    if len(issues) > 60:
        print(f" ... and {len(issues) - 60} more.")


if __name__ == "__main__":
    main()
