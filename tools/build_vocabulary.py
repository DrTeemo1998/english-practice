#!/usr/bin/env python3
"""Generate VOCABULARY.md from index.html.

Extracts every English word (and common phrase) used in the 10,000
practice sentences and writes one Markdown table per initial letter
(A, B, C, ...), with Vietnamese meaning, occurrence count and an
example sentence. Meanings live in VOCAB_MEANINGS inside index.html,
which the app itself also uses for its "Từ điển A–Z" screen,
including part of speech and word forms (do/does/doing/did/done…).

Usage: python3 tools/build_vocabulary.py
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extract(html: str, name: str):
    match = re.search(rf"const {name} = (\[.*?\]|\{{.*?\}});\n", html, re.S)
    if not match:
        raise SystemExit(f"Không tìm thấy {name} trong index.html")
    return json.loads(match.group(1))


IRREGULAR_VERBS = {
    "be": ("am/is/are", "being", "was/were", "been"),
    "do": ("does", "doing", "did", "done"),
    "have": ("has", "having", "had", "had"),
    "go": ("goes", "going", "went", "gone"),
    "buy": ("buys", "buying", "bought", "bought"),
    "bring": ("brings", "bringing", "brought", "brought"),
    "drink": ("drinks", "drinking", "drank", "drunk"),
    "pay": ("pays", "paying", "paid", "paid"),
    "read": ("reads", "reading", "read", "read"),
    "send": ("sends", "sending", "sent", "sent"),
    "write": ("writes", "writing", "wrote", "written"),
    "show": ("shows", "showing", "showed", "shown"),
    "learn": ("learns", "learning", "learned", "learned"),
    "travel": ("travels", "traveling", "traveled", "traveled"),
}
UNCOUNTABLE = {"coffee", "data", "food", "luggage", "music", "pronunciation",
               "software", "vocabulary", "water", "weather", "work"}
PRONOUNS = {"i": "I – me – my – mine", "you": "you – you – your – yours",
            "he": "he – him – his – his", "she": "she – her – her – hers",
            "it": "it – it – its – its", "we": "we – us – our – ours",
            "they": "they – them – their – theirs"}


def _third(v):
    if re.search(r"(s|x|z|ch|sh|o)$", v):
        return v + "es"
    if re.search(r"[^aeiou]y$", v):
        return v[:-1] + "ies"
    return v + "s"


def _ing(v):
    if re.search(r"(jog|plan|stop|shop|chat)$", v):
        return v + v[-1] + "ing"
    if re.search(r"[^aeiou]e$", v) and len(v) > 2:
        return v[:-1] + "ing"
    return v + "ing"


def _past(v):
    if v.endswith("e"):
        return v + "d"
    if re.search(r"[^aeiou]y$", v):
        return v[:-1] + "ied"
    if re.search(r"(jog|plan|stop|shop|chat)$", v):
        return v + v[-1] + "ed"
    return v + "ed"


def verb_forms(lemma):
    if lemma in IRREGULAR_VERBS:
        third, ing, past, pp = IRREGULAR_VERBS[lemma]
    else:
        third, ing, past, pp = _third(lemma), _ing(lemma), _past(lemma), _past(lemma)
    return [lemma, third, ing, past, pp]


def plural(noun):
    if re.search(r"(s|x|z|ch|sh)$", noun):
        return noun + "es"
    if re.search(r"[^aeiou]y$", noun):
        return noun[:-1] + "ies"
    return noun + "s"


def adj_forms(adj):
    irr = {"good": ("better", "best"), "bad": ("worse", "worst"),
           "far": ("farther/further", "farthest/furthest"),
           "near": ("nearer", "nearest"), "late": ("later", "latest"),
           "early": ("earlier", "earliest")}
    if adj in irr:
        return [adj, *irr[adj]]
    if adj in ("single", "spoken", "english", "weekly"):
        return [adj]
    if adj in ("relaxing", "important"):
        return [adj, "more " + adj, "most " + adj]
    if re.search(r"[^aeiou]y$", adj):
        return [adj, adj[:-1] + "ier", adj[:-1] + "iest"]
    if adj.endswith("e"):
        return [adj, adj + "r", adj + "st"]
    return [adj, adj + "er", adj + "est"]


def dict_info(word, is_phrase, word_info):
    """Return (part of speech, forms string) mirroring the app dictionary."""
    if is_phrase:
        verb_phrases = {"back up": ("back", "up"), "check in": ("check", "in"),
                        "check on": ("check", "on"), "look for": ("look", "for"),
                        "write down": ("write", "down"),
                        "go to bed": ("go", "to bed")}
        if word in verb_phrases:
            lemma, rest = verb_phrases[word]
            return "cụm động từ", " – ".join(f"{f} {rest}" for f in verb_forms(lemma))
        if word in ("have to", "has to"):
            return "cụm động từ khuyết thiếu", "have to – has to – had to"
        return "cụm từ cố định", word
    pos, lemma = word_info.get(word, ["danh từ", word])
    if pos == "động từ to be":
        return pos, "am – is – are – was – were – been – being"
    if pos in ("động từ", "trợ động từ phủ định"):
        return pos, " – ".join(verb_forms(lemma))
    if pos == "danh từ":
        if lemma in UNCOUNTABLE:
            return pos, f"{lemma} (không đếm được)"
        return pos, f"{lemma} – {plural(lemma)}"
    if lemma in PRONOUNS:
        return pos, PRONOUNS[lemma]
    if pos.startswith("tính từ"):
        return pos, " – ".join(adj_forms(lemma))
    return pos, word


def collect(sentences, phrases):
    words, phrase_entries = {}, {}
    phrase_res = [
        (phrase, re.compile(rf"\b(?:{pattern})\b", re.I))
        for phrase, _meaning, pattern in phrases
    ]
    for vi, en, _topic in sentences:
        for raw in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", en):
            entry = words.setdefault(
                raw.lower(), {"count": 0, "example_en": en, "example_vi": vi})
            entry["count"] += 1
        for phrase, regex in phrase_res:
            hits = regex.findall(en)
            if not hits:
                continue
            entry = phrase_entries.setdefault(
                phrase, {"count": 0, "example_en": en, "example_vi": vi})
            entry["count"] += len(hits)
    return words, phrase_entries


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    sentences = extract(html, "SENTENCES")
    meanings = extract(html, "VOCAB_MEANINGS")
    phrases = extract(html, "VOCAB_PHRASES")
    word_info = extract(html, "WORD_INFO")
    phrase_meanings = {phrase: meaning for phrase, meaning, _ in phrases}

    words, phrase_entries = collect(sentences, phrases)
    missing = sorted(set(words) - set(meanings))
    if missing:
        raise SystemExit(f"Thiếu nghĩa cho các từ: {', '.join(missing)}")

    entries = [
        (word, meanings[word], e["count"], e["example_en"], e["example_vi"], False)
        for word, e in words.items()
    ] + [
        (phrase, phrase_meanings[phrase], e["count"],
         e["example_en"], e["example_vi"], True)
        for phrase, e in phrase_entries.items()
    ]
    entries.sort(key=lambda e: e[0].lower())
    by_letter = collections.defaultdict(list)
    for entry in entries:
        by_letter[entry[0][0].upper()].append(entry)

    total_tokens = sum(e["count"] for e in words.values())
    out = [
        "# Từ điển A–Z theo chữ cái đầu",
        "",
        f"Toàn bộ **{len(words)} từ** và **{len(phrase_entries)} cụm từ** "
        f"xuất hiện trong **{len(sentences):,} câu** luyện tập "
        f"({total_tokens:,} lượt từ), sắp xếp theo chữ cái đầu, kèm nghĩa "
        "tiếng Việt, từ loại, dạng chia (do/does/doing/did/done…), số lần "
        "xuất hiện và một câu ví dụ. Trong app, chạm **Chia từ & khi nào dùng** "
        "ở mỗi từ để xem trường hợp dùng từng dạng. Cụm từ được đánh "
        "dấu *(cụm từ)*.",
        "",
        "File này được tạo tự động bằng `tools/build_vocabulary.py` từ dữ "
        "liệu trong `index.html`; trong app, chạm **📕 Từ điển A–Z** để "
        "tra cứu, tìm kiếm theo cả dạng chia và nghe phát âm từng từ.",
        "",
        "## Tổng quan",
        "",
        "| Chữ cái | Số mục |",
        "| --- | ---: |",
    ]
    for letter in sorted(by_letter):
        out.append(f"| {letter} | {len(by_letter[letter])} |")
    out.append("")

    for letter in sorted(by_letter):
        group = by_letter[letter]
        out += [f"## {letter} ({len(group)})", "",
                "| Từ | Từ loại | Dạng chia | Nghĩa | Số lần | Ví dụ |",
                "| --- | --- | --- | --- | ---: | --- |"]
        for word, meaning, count, example_en, example_vi, is_phrase in group:
            label = f"{word} *(cụm từ)*" if is_phrase else word
            pos, forms = dict_info(word, is_phrase, word_info)
            out.append(
                f"| {label} | {pos} | {forms} | {meaning} | {count} | "
                f"{example_en} — {example_vi} |")
        out.append("")

    target = ROOT / "VOCABULARY.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {target} ({target.stat().st_size:,} byte): "
          f"{len(words)} từ, {len(phrase_entries)} cụm từ, "
          f"{len(by_letter)} chữ cái")


if __name__ == "__main__":
    main()
