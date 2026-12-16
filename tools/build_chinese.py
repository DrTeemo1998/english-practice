#!/usr/bin/env python3
"""Generate CHINESE.md from index.html.

Reads ZH_DICT (205 Chinese words with Vietnamese meaning, part of
speech and HSK level) and GRAMMAR_ZH (36 HSK grammar points) — the
same data the app's Chinese mode uses — and writes a Markdown
reference: dictionary sorted by pinyin, grammar grouped by HSK level.
The 10,000 Chinese practice sentences are generated in the app from
the same templates as the English ones.

Usage: python3 tools/build_chinese.py
"""
import collections
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def extract(html, name):
    match = re.search(rf"const {name} = (\[.*?\]|\{{.*?\}});", html, re.S)
    if not match:
        raise SystemExit(f"Không tìm thấy {name} trong index.html")
    return json.loads(match.group(1))


def toneless(pinyin):
    return "".join(c for c in unicodedata.normalize("NFD", pinyin)
                   if unicodedata.category(c) != "Mn").replace("ü", "u").lower()


def main():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    zh_dict = extract(html, "ZH_DICT")
    grammar = extract(html, "GRAMMAR_ZH")
    zh_data = extract(html, "ZH_DATA")

    pinyin_of = {}
    def collect(obj):
        if isinstance(obj, list):
            if len(obj) == 2 and all(isinstance(x, str) for x in obj) \
                    and re.search(r"[\u4e00-\u9fff]", obj[0]):
                pinyin_of.setdefault(obj[0], obj[1])
            else:
                for item in obj:
                    collect(item)
        elif isinstance(obj, dict):
            for item in obj.values():
                collect(item)
    collect(zh_data)

    pinyin_of.update({
        "必须": "bìxū", "不": "bù", "步": "bù", "不好": "bù hǎo", "班": "bān",
        "充": "chōng", "餐": "cān", "电": "diàn", "电话": "diànhuà", "订": "dìng",
        "打": "dǎ", "打算": "dǎsuàn", "付": "fù", "会": "huì", "觉": "jiào",
        "浇": "jiāo", "九点": "jiǔ diǎn", "款": "kuǎn", "开始": "kāishǐ",
        "了": "le", "没": "méi", "能": "néng", "跑": "pǎo", "睡": "shuì",
        "需要": "xūyào", "喜欢": "xǐhuan", "延误": "yánwù", "应该": "yīnggāi",
        "因为": "yīnwèi", "正在": "zhèngzài",
    })
    missing = [h for h in zh_dict if h not in pinyin_of]
    if missing:
        raise SystemExit(f"Thiếu pinyin cho: {missing}")

    entries = sorted(zh_dict.items(), key=lambda kv: toneless(pinyin_of[kv[0]]))
    by_hsk = collections.Counter(v[2] for v in zh_dict.values())
    out = [
        "# Tiếng Trung giản thể: từ điển & ngữ pháp HSK",
        "",
        f"Chế độ tiếng Trung của app luyện cùng **10.000 câu** như tiếng Anh "
        f"(chữ giản thể + pinyin, gõ pinyin hoặc chữ Hán đều được chấm), với "
        f"từ điển **{len(zh_dict)} từ** xếp theo pinyin và "
        f"**{len(grammar)} chủ điểm ngữ pháp HSK 1–6**.",
        "",
        "File này được tạo tự động bằng `tools/build_chinese.py` từ dữ liệu "
        "trong `index.html`; trong app, chuyển sang **🇨🇳 Tiếng Trung** rồi "
        "chạm **Từ điển HSK** hoặc **Ngữ pháp HSK**.",
        "",
        "## Từ điển theo pinyin",
        "",
        "| Chữ Hán | Pinyin | Nghĩa | Từ loại | HSK |",
        "| --- | --- | --- | --- | ---: |",
    ]
    for hanzi, (meaning, pos, hsk) in entries:
        out.append(f"| {hanzi} | {pinyin_of[hanzi]} | {meaning} | {pos} | {hsk} |")
    out += ["", "Số từ theo cấp HSK: " +
            ", ".join(f"HSK {k}: {by_hsk[k]}" for k in sorted(by_hsk)) + ".", ""]

    out += ["## Ngữ pháp HSK 1–6", ""]
    current = None
    for g in grammar:
        if g["level"] != current:
            current = g["level"]
            count = sum(1 for x in grammar if x["level"] == current)
            out += [f"### {current} ({count} chủ điểm)", ""]
        tag = "Có trong 10.000 câu" if g["inApp"] else "Mở rộng"
        out += [
            f"#### {g['title']} · *{tag}*",
            "",
            f"- **Công thức:** {g['formula']}",
            f"- **Cách dùng:** {g['usage']}",
            f"- **Ví dụ:** {g['exampleEn']} ({g['examplePinyin']}) — {g['exampleVi']}",
            f"- **Lưu ý:** {g['note']}",
            "",
        ]

    target = ROOT / "CHINESE.md"
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"Đã ghi {target} ({target.stat().st_size:,} byte): "
          f"{len(zh_dict)} từ, {len(grammar)} chủ điểm HSK")


if __name__ == "__main__":
    main()
