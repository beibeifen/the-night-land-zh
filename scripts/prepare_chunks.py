import json
import sys
from pathlib import Path

PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
EN_DIR = PROJECT_DIR / "corpus" / "en"
CHUNKS_DIR = PROJECT_DIR / "corpus" / "chunks"
CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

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

TARGET_WORDS_PER_CHUNK = 1250
MAX_PARAS_PER_CHUNK = 16


def slice_chapter(ch_num: int) -> list[dict]:
    en_file = EN_DIR / f"chapter-{ch_num:02d}.json"
    if not en_file.exists():
        raise FileNotFoundError(f"Missing {en_file}")
    doc = json.loads(en_file.read_text(encoding="utf-8"))
    paras = doc["paragraphs"]
    title_en = doc["title_en"]
    title_zh = CHAPTER_TITLES_ZH[ch_num]

    raw_batches: list[list[dict]] = []
    cur_batch: list[dict] = []
    cur_words = 0

    for p in paras:
        w = len(p["en"].split())
        if cur_batch and (
            (cur_words + w > TARGET_WORDS_PER_CHUNK and len(cur_batch) >= 6)
            or len(cur_batch) >= MAX_PARAS_PER_CHUNK
        ):
            raw_batches.append(cur_batch)
            cur_batch = []
            cur_words = 0
        cur_batch.append(p)
        cur_words += w

    if cur_batch:
        # Merge tiny trailing batch (<= 3 paras and < 350 words) into previous batch
        if len(raw_batches) > 0 and len(cur_batch) <= 3 and cur_words < 350:
            raw_batches[-1].extend(cur_batch)
        else:
            raw_batches.append(cur_batch)

    total_chunks = len(raw_batches)
    chunk_records = []
    prev_tail: list[dict] = []

    for idx, batch in enumerate(raw_batches, start=1):
        chunk_id = f"ch{ch_num:02d}_chunk{idx:02d}"
        word_cnt = sum(len(p["en"].split()) for p in batch)
        chunk_obj = {
            "chunk_id": chunk_id,
            "chapter": ch_num,
            "title_en": title_en,
            "title_zh": title_zh,
            "chunk_index": idx,
            "total_chunks_in_chapter": total_chunks,
            "word_count": word_cnt,
            "paragraph_count": len(batch),
            "prev_context": prev_tail,
            "paragraphs": batch,
        }
        out_path = CHUNKS_DIR / f"{chunk_id}.json"
        out_path.write_text(
            json.dumps(chunk_obj, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        chunk_records.append(
            {
                "chunk_id": chunk_id,
                "chapter": ch_num,
                "chunk_index": idx,
                "total_chunks_in_chapter": total_chunks,
                "word_count": word_cnt,
                "paragraph_count": len(batch),
                "first_id": batch[0]["id"],
                "last_id": batch[-1]["id"],
            }
        )
        prev_tail = batch[-2:]

    return chunk_records


def main():
    args = sys.argv[1:]
    if not args or "--all" in args:
        chapters = list(range(1, 18))
    else:
        chapters = [int(a) for a in args]

    all_records = []
    for ch in chapters:
        recs = slice_chapter(ch)
        all_records.extend(recs)
        print(
            f"Ch {ch:02d} ({CHAPTER_TITLES_ZH[ch]}): {len(recs)} chunks | "
            + ", ".join(
                f"{r['chunk_id']}({r['paragraph_count']}p/{r['word_count']}w)"
                for r in recs
            )
        )

    print(f"Total chunks prepared: {len(all_records)}")


if __name__ == "__main__":
    main()
