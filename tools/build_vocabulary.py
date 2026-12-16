#!/usr/bin/env python3
"""Generate VOCABULARY.md from index.html.

Extracts every English word used in the 10,000 practice sentences,
groups the words (and common phrases) by topic, and writes a Markdown
table per topic with Vietnamese meaning, occurrence count and an
example sentence. Meanings live in VOCAB_MEANINGS inside index.html,
which the app itself also uses for its "Từ vựng theo chủ đề" screen.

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
    topics = []
    buckets = {}
    phrase_res = [
        (phrase, meaning, re.compile(rf"\b(?:{pattern})\b", re.I))
        for phrase, meaning, pattern in phrases
    ]
    for vi, en, topic in sentences:
        if topic not in buckets:
            topics.append(topic)
            buckets[topic] = {"words": {}, "phrases": {}}
        bucket = buckets[topic]
        for raw in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", en):
            word = raw.lower()
            entry = bucket["words"].setdefault(
                word, {"count": 0, "example_en": en, "example_vi": vi})
            entry["count"] += 1
        for phrase, _meaning, regex in phrase_res:
            hits = regex.findall(en)
            if not hits:
                continue
            entry = bucket["phrases"].setdefault(
                phrase, {"count": 0, "example_en": en, "example_vi": vi})
            entry["count"] += len(hits)
    return topics, buckets


def table(rows):
    lines = ["| Từ | Nghĩa | Số lần | Ví dụ |", "| --- | --- | ---: | --- |"]
    for word, meaning, count, example_en, example_vi in rows:
        lines.append(
            f"| {word} | {meaning} | {count} | {example_en} — {example_vi} |")
    return lines


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    sentences = extract(html, "SENTENCES")
    meanings = extract(html, "VOCAB_MEANINGS")
    phrases = extract(html, "VOCAB_PHRASES")
    phrase_meanings = {phrase: meaning for phrase, meaning, _ in phrases}

    all_words = {
        w.lower()
        for _vi, en, _topic in sentences
        for w in re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", en)
    }
    missing = sorted(all_words - set(meanings))
    if missing:
        raise SystemExit(f"Thiếu nghĩa cho các từ: {', '.join(missing)}")

    topics, buckets = collect(sentences, phrases)
    total_tokens = sum(
        len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", en))
        for _vi, en, _topic in sentences)

    out = [
        "# Từ vựng tổng hợp theo chủ đề",
        "",
        f"Toàn bộ **{len(all_words)} từ** xuất hiện trong "
        f"**{len(sentences):,} câu** luyện tập "
        f"({total_tokens:,} lượt từ), tổng hợp theo "
        f"{len(topics)} chủ đề, kèm nghĩa tiếng Việt, số lần xuất hiện "
        "trong chủ đề và một câu ví dụ. Một từ có thể xuất hiện ở nhiều "
        "chủ đề nên được liệt kê ở từng chủ đề đó.",
        "",
        "File này được tạo tự động bằng `tools/build_vocabulary.py` từ dữ "
        "liệu trong `index.html`; trong app, chạm **📚 Từ vựng theo chủ "
        "đề** để xem, tìm kiếm và nghe phát âm từng từ.",
        "",
        "## Tổng quan",
        "",
        "| Chủ đề | Số câu | Số từ | Số cụm từ |",
        "| --- | ---: | ---: | ---: |",
    ]
    sentence_counts = collections.Counter(topic for _vi, _en, topic in sentences)
    for topic in topics:
        bucket = buckets[topic]
        out.append(
            f"| {topic} | {sentence_counts[topic]:,} | "
            f"{len(bucket['words'])} | {len(bucket['phrases'])} |")
    out.append("")

    for topic in topics:
        bucket = buckets[topic]
        out += [f"## {topic}", ""]
        if bucket["phrases"]:
            out += [f"### Cụm từ hay gặp ({len(bucket['phrases'])})", ""]
            out += table(
                (phrase, phrase_meanings[phrase], e["count"],
                 e["example_en"], e["example_vi"])
                for phrase, e in sorted(bucket["phrases"].items()))
            out.append("")
        out += [f"### Từ vựng ({len(bucket['words'])})", ""]
        out += table(
            (word, meanings[word], e["count"], e["example_en"], e["example_vi"])
            for word, e in sorted(bucket["words"].items()))
        out.append("")

    target = ROOT / "VOCABULARY.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {target} ({target.stat().st_size:,} byte): "
          f"{len(all_words)} từ, {len(topics)} chủ đề")


if __name__ == "__main__":
    main()
