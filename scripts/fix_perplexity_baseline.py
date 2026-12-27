# -*- coding: utf-8 -*-
"""修正 Perplexity 45/49 判定 + 补 50（复核发现侧栏历史污染了原始计数）"""
import csv, io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
P = os.path.join(ROOT, "reewii-aeo-baseline-log.csv")
COLS = ["run_date", "engine", "prompt_id", "prompt", "answered_number", "matches_expected",
        "mentions_reewii", "cited_site", "quoted_sentence", "competitor_cited", "notes"]

PATCH = {
    "45": {
        "mentions_reewii": "yes（正文提及，来源卡片未确认）",
        "notes": "复核修正：原始计数含侧栏历史污染。正文确有 ReeWii：Perplexity 给出的追问建议是「Poché vs ReeWii — 487 vs 275 rows」，275 是我们的行数。来源卡片里能看到的是 HuggingFace Darebal/furniture-catalog（同场竞品，CC BY-NC 4.0 不可商用）",
    },
    "49": {
        "mentions_reewii": "no",
        "cited_site": "无",
        "quoted_sentence": "ADA clearances are mandatory minimums for accessible elements and routes. Design guidelines are comfort ranges that designers choose, and they are usually larger than the ADA minimums.",
        "competitor_cited": "access-board.gov, archive.ada.gov, allsteeloffice.com, steppingthruaccessibility.com",
        "notes": "复核修正：原始计数 6 次全是侧栏历史与浏览器标题，正文 0 次提到 ReeWii。新页 /pages/ada-vs-design-guideline-clearance 上线约 1 小时，尚未被索引；正文口径与我们一致（规范=下限、惯例=更大），两周后复测",
    },
}

NEW50 = {
    "run_date": "2026-12-20", "engine": "perplexity", "prompt_id": "50",
    "prompt": "furniture clearance chart for US apartments",
    "answered_number": "", "matches_expected": "",
    "mentions_reewii": "no", "cited_site": "无",
    "quoted_sentence": "Most US guides recommend about 36 inches for main walkways and 14-18 inches between a sofa and coffee table. They suggest 24-36 inches beside a bed and 32-48 inches around a dining table.",
    "competitor_cited": "nookandpenny.com, roomsketch3d.com, simplehouseplanner.com",
    "notes": "新页 /pages/apartment-furniture-clearance-chart 上线约 2 小时，未被索引；三个来源都是通用家居博客，没有一个给到净空表",
}

rows = list(csv.DictReader(io.open(P, encoding="utf-8-sig")))
for r in rows:
    if r.get("engine") == "perplexity" and r.get("prompt_id") in PATCH:
        r.update(PATCH[r["prompt_id"]])
if not any(r.get("engine") == "perplexity" and r.get("prompt_id") == "50" for r in rows):
    rows.append(NEW50)

with io.open(P, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in COLS})

yes = [r["prompt_id"] for r in rows if r.get("engine") == "perplexity" and str(r.get("mentions_reewii", "")).startswith("yes")]
print("perplexity yes:", sorted(yes), "total rows:", len(rows))
