# -*- utf-8 -*-
"""自查：把「handle -> 打包类目 + 首问」导出来人工过一遍，找出明显错配。"""
import json, io, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_collection_faq as A

rows = A.BUCKETS
out = []
for r in rows:
    pk, st = A.pick_pack(r["bucket"], r["handle"])
    faq = A.build(r["title"], r["bucket"], r["handle"])
    out.append({"handle": r["handle"], "bucket": r["bucket"], "pack": pk, "style": st,
                "n": len(faq), "q1": faq[1]["q"] if faq else ""})
json.dump(out, io.open(os.path.join(HERE, "..", "dist", "collection_faq_map.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

from collections import Counter
c = Counter(o["pack"] for o in out)
print("类目分布:", dict(c))
print("问答条数分布:", dict(Counter(o["n"] for o in out)))

# 明显可疑：handle 关键词与打包类目冲突
SUS = [("torch", "lighting"), ("tiki", "lighting"), ("fountain", "decor"), ("ceiling-fan", "lighting")]
for kw, pk in SUS:
    hits = [o for o in out if kw in o["handle"]]
    for h in hits:
        print("  可疑 %-40s pack=%-12s q1=%s" % (h["handle"], h["pack"], h["q1"][:60]))

print("\n抽样 40 条：")
import random
random.seed(7)
for o in random.sample(out, 40):
    print("  %-46s %-12s %s" % (o["handle"], o["pack"], o["q1"][:64]))
