# -*- utf-8 -*-
import io, json, re, collections
plan = json.load(io.open("dist/product_seo_title_plan.json", encoding="utf-8"))
COL = set("gray grey black white beige brown tan blue navy green sage red pink purple gold silver rose chrome brass bronze copper walnut oak pine maple birch wood wooden metal steel iron velvet linen cotton leather fabric rattan wicker glass marble stone ceramic".split())
susp = []
for p in plan:
    if p["kind"] != "dup+attr":
        continue
    tail = p["new"].rsplit(" - ", 1)[-1]
    w = tail.lower().split()
    if len(w) == 1 and w[0] not in COL:
        susp.append((p["handle"], p["new"]))
print("dup+attr total", sum(1 for p in plan if p["kind"] == "dup+attr"), "| suspicious tails", len(susp))
for h, t in susp[:15]:
    print("  ", h[:34], "|", t)
# distribution of tails
c = collections.Counter(p["new"].rsplit(" - ", 1)[-1] for p in plan if p["kind"] == "dup+attr")
print("top tails:", c.most_common(12))
ms = [p for p in plan if p["kind"] == "missing"]
lens = [len(p["new"]) for p in ms]
print("missing n", len(ms), "avg len", round(sum(lens)/len(lens), 1), "min", min(lens), "max", max(lens))
