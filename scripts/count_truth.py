# -*- coding: utf-8 -*-
"""统计真值：表数 / 行数 / 列数（以 dist/huggingface/data/*.csv 为准）。"""
import csv
import io
import os

D = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\huggingface\data"
files = sorted(f for f in os.listdir(D) if f.lower().endswith(".csv"))
rows = cols = 0
per = []
for f in files:
    with io.open(os.path.join(D, f), encoding="utf-8-sig", newline="") as fh:
        rd = list(csv.reader(fh))
    hdr = [c for c in rd[0]] if rd else []
    body = [r for r in rd[1:] if any(x.strip() for x in r)]
    per.append((f, len(body), len(hdr)))
    rows += len(body)
    cols += len(hdr)
print("tables=%d rows=%d columns=%d" % (len(files), rows, cols))
for f, r, c in per:
    print("  %-38s rows=%-4d cols=%d" % (f, r, c))
