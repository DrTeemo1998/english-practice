#!/usr/bin/env python3
"""Generate GRAMMAR.md from index.html.

Reads the GRAMMAR array (CEFR A1-C1 grammar points, the same data the
app's "Ngữ pháp CEFR" screen uses) and writes a Markdown reference
grouped by CEFR level.

Usage: python3 tools/build_grammar.py
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVEL_LABELS = {
    "A1": "A1 · Cơ bản",
    "A2": "A2 · Sơ cấp",
    "B1": "B1 · Trung cấp",
    "B2": "B2 · Trung cao cấp",
    "C1": "C1 · Cao cấp",
}


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    match = re.search(r"const GRAMMAR = (\[.*?\]);\n", html, re.S)
    if not match:
        raise SystemExit("Không tìm thấy GRAMMAR trong index.html")
    grammar = json.loads(match.group(1))
    by_level = collections.defaultdict(list)
    for entry in grammar:
        by_level[entry["level"]].append(entry)
    in_app = sum(1 for e in grammar if e["inApp"])

    out = [
        "# Ngữ pháp CEFR A1–C1",
        "",
        f"Toàn bộ **{len(grammar)} chủ điểm ngữ pháp** theo khung tham chiếu "
        "châu Âu CEFR (chuẩn quốc tế), từ A1 đến C1. "
        f"**{in_app} chủ điểm** có nhãn *Có trong 10.000 câu* là cấu trúc "
        "xuất hiện trong bài luyện của app, với câu ví dụ lấy trực tiếp từ "
        "dữ liệu luyện tập; các chủ điểm còn lại là phần mở rộng để học tiếp.",
        "",
        "File này được tạo tự động bằng `tools/build_grammar.py` từ dữ liệu "
        "trong `index.html`; trong app, chạm **📖 Ngữ pháp CEFR** để lọc "
        "theo cấp độ, tìm kiếm và nghe câu ví dụ.",
        "",
        "## Tổng quan",
        "",
        "| Cấp độ | Số chủ điểm | Có trong 10.000 câu |",
        "| --- | ---: | ---: |",
    ]
    for level in LEVEL_LABELS:
        group = by_level[level]
        out.append(
            f"| {LEVEL_LABELS[level]} | {len(group)} | "
            f"{sum(1 for e in group if e['inApp'])} |")
    out.append("")

    for level, label in LEVEL_LABELS.items():
        group = by_level[level]
        out += [f"## {label} ({len(group)} chủ điểm)", ""]
        for e in group:
            tag = "Có trong 10.000 câu" if e["inApp"] else "Mở rộng"
            out += [
                f"### {e['title']} · *{tag}*",
                "",
                f"- **Công thức:** {e['formula']}",
                f"- **Cách dùng:** {e['usage']}",
                f"- **Ví dụ:** {e['exampleEn']} — {e['exampleVi']}",
                f"- **Lưu ý:** {e['note']}",
                "",
            ]

    target = ROOT / "GRAMMAR.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {target} ({target.stat().st_size:,} byte): "
          f"{len(grammar)} chủ điểm, {in_app} có trong 10.000 câu")


if __name__ == "__main__":
    main()
