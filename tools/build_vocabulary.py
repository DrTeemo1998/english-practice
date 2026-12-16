#!/usr/bin/env python3
"""Generate VOCABULARY.md from index.html.

Extracts every English word (and common phrase) used in the 10,000
practice sentences and writes one Markdown table per initial letter
(A, B, C, ...), with Vietnamese meaning, occurrence count and an
example sentence. Meanings live in VOCAB_MEANINGS inside index.html,
which the app itself also uses for its "Từ vựng A–Z" screen.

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
        "# Từ vựng A–Z theo chữ cái đầu",
        "",
        f"Toàn bộ **{len(words)} từ** và **{len(phrase_entries)} cụm từ** "
        f"xuất hiện trong **{len(sentences):,} câu** luyện tập "
        f"({total_tokens:,} lượt từ), sắp xếp theo chữ cái đầu, kèm nghĩa "
        "tiếng Việt, số lần xuất hiện và một câu ví dụ. Cụm từ được đánh "
        "dấu *(cụm từ)*.",
        "",
        "File này được tạo tự động bằng `tools/build_vocabulary.py` từ dữ "
        "liệu trong `index.html`; trong app, chạm **📚 Từ vựng A–Z** để "
        "xem, tìm kiếm và nghe phát âm từng từ.",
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
                "| Từ | Nghĩa | Số lần | Ví dụ |", "| --- | --- | ---: | --- |"]
        for word, meaning, count, example_en, example_vi, is_phrase in group:
            label = f"{word} *(cụm từ)*" if is_phrase else word
            out.append(
                f"| {label} | {meaning} | {count} | "
                f"{example_en} — {example_vi} |")
        out.append("")

    target = ROOT / "VOCABULARY.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {target} ({target.stat().st_size:,} byte): "
          f"{len(words)} từ, {len(phrase_entries)} cụm từ, "
          f"{len(by_letter)} chữ cái")


if __name__ == "__main__":
    main()
