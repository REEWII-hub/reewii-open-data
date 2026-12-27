# -*- coding: utf-8 -*-
"""Pairwise jaccard / containment inside each style group from the saved id sets."""
import io, json, os

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
d = json.load(io.open(os.path.join(DIST, "style-set-equality.json"), encoding="utf-8"))
sets = d["sets"]
refs = d["menu_refs"]

for style, hs in sets.items():
    hs = {h: set(v) for h, v in hs.items()}
    names = sorted(hs, key=lambda x: -len(hs[x]))
    print("\n===== %s =====" % style)
    printed = False
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            sa, sb = hs[a], hs[b]
            inter = len(sa & sb)
            j = inter / max(1, len(sa | sb))
            cont = inter / max(1, min(len(sa), len(sb)))
            if j >= 0.25 or cont >= 0.60:
                printed = True
                print("  %-44s %-44s shared=%3d jac=%.2f contain=%.2f"
                      % (a, b, inter, j, cont))
    if not printed:
        print("  (no pair above jac 0.25 / contain 0.60)")
