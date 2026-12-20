import json
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

SE_DIR = Path(r"C:\Users\yuanrun\.gemini\antigravity\brain\fcb26823-d176-4e0e-bf89-33c8e8bfb24d\scratch\se-night-land\src\epub\text")
PROJECT_DIR = Path(r"e:\Projects\github_star\the-night-land-zh")
EN_OUT_DIR = PROJECT_DIR / "corpus" / "en"
EN_OUT_DIR.mkdir(parents=True, exist_ok=True)


def inner_text_preserve_em(elem: ET.Element) -> str:
    parts: list[str] = []
    if elem.text:
        parts.append(elem.text)
    for child in elem:
        tag = child.tag.split("}")[-1]
        child_str = inner_text_preserve_em(child)
        if tag in ("i", "em"):
            parts.append(f"*{child_str}*")
        elif tag == "br":
            parts.append("\n")
        else:
            parts.append(child_str)
        if child.tail:
            parts.append(child.tail)
    raw = "".join(parts)
    # Collapse horizontal whitespace while keeping explicit newlines
    raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
    raw = re.sub(r"\n +", "\n", raw)
    return raw.strip()


chapter_files = sorted(
    SE_DIR.glob("chapter-*.xhtml"),
    key=lambda p: int(re.search(r"(\d+)", p.stem).group(1)),
)

manifest = []
total_words = 0
proper_phrases: Counter[str] = Counter()
phrase_chapters: dict[str, set[int]] = defaultdict(set)

# Match multi-word capitalized terms like "House of Silence", "Great Redoubt", "Road Where the Silent Ones Walk", "Earth-Current"
CAP_PHRASE_RE = re.compile(
    r"\b(?:[A-Z][a-z]+(?:-[A-Z][a-z]+)?(?:\s+(?:of|the|in|where|that|and|by)\s+|\s+)){0,4}[A-Z][a-z]+(?:-[A-Z][a-z]+)?\b"
)

STOP_SINGLE = {
    "The", "And", "But", "For", "Yet", "Now", "Then", "There", "Here", "When",
    "Where", "While", "Though", "Because", "That", "This", "These", "Those",
    "What", "Which", "Who", "Whom", "Whose", "How", "Why", "All", "Some", "Any",
    "Many", "Much", "More", "Most", "Such", "Same", "Other", "Another", "Each",
    "Every", "Either", "Neither", "Both", "Few", "Little", "Own", "Very", "Even",
    "Still", "Also", "Only", "Just", "Ever", "Never", "Always", "Often", "Soon",
    "Once", "Again", "Thus", "Therefore", "Wherefore", "Moreover", "Indeed",
    "Verily", "Yea", "Nay", "Lo", "Behold", "Alas", "Oh", "Ah", "Come", "Go",
    "Know", "Think", "See", "Look", "Hear", "Listen", "Speak", "Say", "Said",
    "Tell", "Told", "Make", "Made", "Take", "Took", "Give", "Gave", "Find",
    "Found", "Keep", "Kept", "Let", "Put", "Set", "Seem", "Seemed", "Came",
    "Went", "Saw", "Knew", "Felt", "Thought", " stood", "Upon", "Into", "Unto",
    "From", "With", "Within", "Without", "Through", "Throughout", "Between",
    "Among", "Against", "About", "Above", "Below", "Beneath", "Under", "Over",
    "Before", "After", "Since", "Until", "Till", "During", "Toward", "Towards",
    "Around", "Across", "Along", "Behind", "Beyond", "Near", "Nigh", "Far",
    "Down", "Up", "Out", "Off", "Away", "Back", "Forth", "Onward", "Forward",
    "He", "Him", "His", "Himself", "She", "Her", "Hers", "Herself", "It", "Its",
    "Itself", "We", "Us", "Our", "Ours", "Ourselves", "You", "Your", "Yours",
    "Thou", "Thee", "Thy", "Thine", "Thyself", "Ye", "They", "Them", "Their",
    "Theirs", "Themselves", "My", "Mine", "Myself", "Me", "One", "Ones", "None",
    "Nothing", "Something", "Anything", "Everything", "Someone", "Anyone",
    "Everyone", "Man", "Men", "Woman", "Women", "Time", "Times", "Day", "Days",
    "Way", "Ways", "Place", "Places", "Thing", "Things", "Part", "Side", "End",
    "Hand", "Hands", "Eye", "Eyes", "Face", "Head", "Heart", "Mind", "Soul",
    "Spirit", "Voice", "Word", "Words", "Life", "Death", "Love", "Fear", "Hope",
    "Sleep", "Dream", "Light", "Dark", "Darkness", "Shadow", "Silence", "Sound",
    "Earth", "World", "Air", "Fire", "Water", "Stone", "Rock", "Hill", "Hills",
    "Plain", "Valley", "Road", "Door", "Gate", "Wall", "Tower", "Room", "Hour",
    "Hours", "Moment", "Year", "Years", "Age", "Ages", "Chapter", "God", "Lord",
    "Lady", "Master", "People", "Folk", "Child", "Youth", "Maid", "Maiden",
    "Being", "Having", "Doing", "Going", "Coming", "Looking", "Seeing", "Knowing",
    "Feeling", "Thinking", "Saying", "Speaking", "Standing", "Sitting", "Lying",
    "Walking", "Running", "Passing", "Turning", "Holding", "Taking", "Making",
    "Giving", "Bringing", "Leaving", "Finding", "Keeping", "Putting", "Setting",
    "Perchance", "Haply", "Mayhap", "Methinks", "Forthwith", "Straightway",
    "Anon", "Ere", "Whiles", "Albeit", "Notwithstanding", "Nevertheless",
    "Whereupon", "Whereat", "Thereon", "Therein", "Thereof", "Thereby", "Herein",
    "Truly", "Surely", "Certes", "Doubtless", "Maybe", "Perhaps", "Almost",
    "Nearly", "Quite", "Rather", "Somewhat", "Enough", "Too", "So", "As", "If",
    "Unless", "Whether", "Lest", "Nor", "Or", "Either", "Neither",
}

for ch_path in chapter_files:
    ch_num = int(re.search(r"(\d+)", ch_path.stem).group(1))
    tree = ET.parse(ch_path)
    root = tree.getroot()

    roman = ""
    title_en = ""
    paragraphs = []

    # Extract header
    for hgroup in root.iter():
        t = hgroup.tag.split("}")[-1]
        if t == "h2":
            # Check child spans or direct text
            spans = list(hgroup)
            if spans:
                for sp in spans:
                    ep_type = ""
                    for k, v in sp.attrib.items():
                        if k.endswith("type"):
                            ep_type = v
                    txt = inner_text_preserve_em(sp)
                    if "ordinal" in ep_type:
                        roman = txt
                    elif "title" in ep_type:
                        title_en = txt
            else:
                title_en = inner_text_preserve_em(hgroup)

    # Extract body paragraphs inside section
    p_idx = 0
    for elem in root.iter():
        t = elem.tag.split("}")[-1]
        if t == "p":
            txt = inner_text_preserve_em(elem)
            if not txt:
                continue
            p_idx += 1
            paragraphs.append({
                "id": f"c{ch_num:02d}-p{p_idx:03d}",
                "en": txt,
            })

            # Scan capitalized phrases (ignore very start of sentence if single common word)
            plain = txt.replace("*", "")
            for m in CAP_PHRASE_RE.finditer(plain):
                phrase = m.group(0).strip()
                if " " not in phrase and "-" not in phrase:
                    if phrase in STOP_SINGLE or len(phrase) < 4:
                        continue
                    # Check if preceded by sentence-initial punctuation
                    start_pos = m.start()
                    prefix = plain[max(0, start_pos - 3):start_pos]
                    if start_pos == 0 or any(ch in prefix for ch in ".!?“\"'—"):
                        # Still count if it's a known non-English name; we filter by mid-sentence occurrences too
                        pass
                proper_phrases[phrase] += 1
                phrase_chapters[phrase].add(ch_num)

    ch_words = sum(len(p["en"].split()) for p in paragraphs)
    total_words += ch_words

    ch_doc = {
        "chapter": ch_num,
        "roman": roman or str(ch_num),
        "title_en": title_en,
        "word_count": ch_words,
        "paragraph_count": len(paragraphs),
        "paragraphs": paragraphs,
    }
    out_file = EN_OUT_DIR / f"chapter-{ch_num:02d}.json"
    out_file.write_text(json.dumps(ch_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest.append({
        "chapter": ch_num,
        "roman": ch_doc["roman"],
        "title_en": title_en,
        "word_count": ch_words,
        "paragraph_count": len(paragraphs),
    })

(PROJECT_DIR / "corpus" / "manifest.json").write_text(
    json.dumps({"total_words": total_words, "chapters": manifest}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)

print(f"Total chapters: {len(manifest)} | Total English words: {total_words:,}")
for m in manifest:
    print(f"  Ch {m['chapter']:02d} ({m['roman']}): {m['title_en']} — {m['word_count']:,} words, {m['paragraph_count']} paras")

print("\nTop 85 Recurring Capitalized Proper Nouns & Phrases across the book:")
top_terms = [
    (term, cnt, sorted(phrase_chapters[term]))
    for term, cnt in proper_phrases.most_common(140)
    if cnt >= 5
]
for term, cnt, chs in top_terms[:85]:
    ch_range = f"Ch{chs[0]}..{chs[-1]}" if len(chs) > 1 else f"Ch{chs[0]}"
    print(f"  {term:<38} count={cnt:<4} ({ch_range}, {len(chs)} chs)")
