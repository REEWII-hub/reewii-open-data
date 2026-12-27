# -*- utf-8 -*-
"""把 look/tour 的 3 问补到 5 问：合并 data/look_tour_faq.json + data/look_tour_faq_more.json。"""
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "data", "look_tour_faq.json")
MORE = os.path.join(ROOT, "data", "look_tour_faq_more.json")
OUT = os.path.join(ROOT, "data", "look_tour_faq_5q.json")
BAK = os.path.join(ROOT, "data", "look_tour_faq_3q_backup.json")

base = json.load(io.open(BASE, encoding="utf-8"))
more = json.load(io.open(MORE, encoding="utf-8"))["items"]

if not os.path.exists(BAK):
    json.dump(base, io.open(BAK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("backup ->", BAK)

out, missing, dup = {}, [], []
for h, v in base.items():
    faq = list(v["faq"])
    for it in more.get(h, []):
        if any(x["q"] == it["q"] for x in faq):
            dup.append((h, it["q"]))
            continue
        faq.append(it)
    if len(faq) < 5:
        missing.append((h, len(faq)))
    out[h] = {"heading": v["heading"], "faq": faq}

for h in more:
    if h not in base:
        missing.append(("新增未在基础表:", h))

json.dump(out, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pages:", len(out), "| <5 问:", missing, "| 重复跳过:", dup)
print("条数分布:", sorted(set(len(v["faq"]) for v in out.values())))
