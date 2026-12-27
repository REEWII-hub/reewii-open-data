# -*- utf-8 -*-
"""What exactly is left: the 888 duplicate groups, split by why the script skipped them."""
import collections, io, json, re
rows = json.load(io.open("dist/products_snapshot.json", encoding="utf-8"))
by = collections.defaultdict(list)
for r in rows:
    t = ((r.get("seo") or {}).get("title") or "").strip().lower()
    if t:
        by[t].append(r)
groups = [v for v in by.values() if len(v) > 1]
print("dup groups", len(groups), "| products", sum(len(g) for g in groups))
sizes = collections.Counter(len(g) for g in groups)
print("group size histogram", sorted(sizes.items())[:8])
# pin down what differs between siblings in each group
feat = 0
samples = []
for g in groups:
    toks = []
    for r in g:
        toks.append(set(x for x in re.split(r"[-_ ]+", r["handle"].lower()) if x))
    common = set.intersection(*toks)
    diffs = [sorted(t - common) for t in toks]
    if any(d for d in diffs):
        feat += 1
        if len(samples) < 6:
            samples.append((g[0]["seo"]["title"][:60], [d[:4] for d in diffs]))
print("groups where handles DO differ by some token:", feat)
for s in samples:
    print(" ", s[0], "->", s[1])
