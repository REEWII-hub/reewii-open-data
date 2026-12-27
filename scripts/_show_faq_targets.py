# -*- utf-8 -*-
import json, io
p = json.load(io.open("dist/coll_faq_next_targets.json", encoding="utf-8"))
print("targets", len(p))
for r in p[:12]:
    print("%-34s n=%-5d shared=%d  %s" % (r.get("handle", ""), r.get("n", 0), r.get("shared", 0), (r.get("ab") or "")[:90].replace("\n", " ")))
