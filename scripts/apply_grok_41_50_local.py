# -*- coding: utf-8 -*-
"""把 Grok 41–50 十行写回本地基线表（canvas 已关闭，先备份）。"""
import csv, io, json, os, shutil

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
SRC = os.path.join(ROOT, "reewii-aeo-baseline-log.csv")
BAK = SRC + ".bak-2026-12-20"
shutil.copy2(SRC, BAK)

rows = list(csv.reader(io.open(SRC, encoding="utf-8-sig", newline="")))
head, body = rows[0], [r for r in rows[1:] if any(c.strip() for c in r)]

payload = json.load(io.open(os.path.join(ROOT, "dist", "grok_e_group_put.json"), encoding="utf-8"))
sh = payload["sheets"][0]
assert sh["columns"] == head, "列不一致"

have = {(r[1], str(r[2])) for r in body}
new = [r for r in sh["data"] if ("grok", str(r[2])) not in have]
print("原 %d 行 + 新 %d 行" % (len(body), len(new)))

with io.open(SRC, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, quoting=csv.QUOTE_MINIMAL)
    w.writerow(head)
    for r in body:
        w.writerow(r)
    for r in new:
        w.writerow(r)

chk = [r for r in csv.reader(io.open(SRC, encoding="utf-8-sig", newline=""))][1:]
chk = [r for r in chk if any(c.strip() for c in r)]
print("写回 %d 行 / %d 字节 | backup %s" % (len(chk), os.path.getsize(SRC), os.path.basename(BAK)))
print("engines:", {e: sum(1 for r in chk if r[1] == e) for e in sorted({r[1] for r in chk})})
print("grok ids:", sorted([r[2] for r in chk if r[1] == "grok"], key=int))
