# -*- coding: utf-8 -*-
"""把 Grok 41–50 十行并入基线表，输出完整副本（canvas 通道 504，不改原文件）。"""
import csv, io, json, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
SRC = os.path.join(ROOT, "reewii-aeo-baseline-log.csv")
OUT = os.path.join(ROOT, "reewii-aeo-baseline-log-grok41-50.csv")

raw = io.open(SRC, encoding="utf-8-sig", newline="").read()
rows = list(csv.reader(io.StringIO(raw)))
head, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]
print("原表 %d 行数据, 表头 %d 列" % (len(body), len(head)))

payload = json.load(io.open(os.path.join(ROOT, "dist", "grok_e_group_put.json"), encoding="utf-8"))
sh = payload["sheets"][0]
cols = sh["columns"]
if cols != head:
    print("列不一致:", cols)
    raise SystemExit
new = sh["data"]
print("待写 %d 行, prompt_id: %s" % (len(new), [r[2] for r in new]))
ids = {(r[1], str(r[2])) for r in body}
dup = [r for r in new if ("grok", str(r[2])) in ids]
print("重复跳过:", [r[2] for r in dup])
new = [r for r in new if ("grok", str(r[2])) not in ids]

with io.open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
    w.writerow(head)
    for r in body:
        w.writerow(r)
    for r in new:
        w.writerow(r)
print("写出 %s | %d 行 | %d 字节" % (os.path.basename(OUT), len(body) + len(new), os.path.getsize(OUT)))
