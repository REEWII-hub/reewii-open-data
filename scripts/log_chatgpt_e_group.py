# -*- coding: utf-8 -*-
import csv, io, os
CSV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-aeo-baseline-log.csv"
RUN = "2026-12-20"
ROWS = [
    ("41", "where can I find open furniture dimension data", "no", "no", "no",
     "generic: 'there are several useful sources' — structured product data vs downloadable datasets; no ReeWii, no Zenodo",
     "none named", "ChatGPT free plan, no web search in session; model-memory answer only"),
    ("47", "what is ReeWii", "yes", "yes", "no",
     "REEWII is a home and furniture brand focused on the US market, positioned around affordable, practical, and stylish home furnishings. REEWII aims to combine the strengths of three types of retailers: IKEA / Amazon Home / Target Home",
     "none", "entity recognised from memory, no site citation (no browsing)"),
    ("48", "ReeWii open data how many datasets", "24 datasets / 275 rows", "yes", "no",
     "According to ReeWii's latest published Open Data repository, ReeWii currently has 24 furniture datasets, containing 275 data rows.",
     "none", "also rendered the full 24-row table with per-table row counts (Clearance 23, Mattress 9, Sofa 10, Dining 12, Wardrobe 12, Rug 14, Coffee 10, TV 8, Kitchen Island 10, Desk&Chair 8, Bookshelf 10, Curtain 9) - all match the published set"),
]
with io.open(CSV, "r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.reader(f))
head, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
exist = {(r[1], r[2]) for r in body if len(r) > 2}
added = 0
for pid, prompt, num, match, ment, quote, comp, note in ROWS:
    if ("chatgpt", pid) in exist:
        continue
    body.append([RUN, "chatgpt", pid, prompt, num, match, ment, "chatgpt.com (no source chips shown)" if ment == "yes" else "n/a",
                 quote, comp, note])
    added += 1
with io.open(CSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f); w.writerow(head); w.writerows(body)
print("added", added, "| rows", len(body), "| size", os.path.getsize(CSV))
