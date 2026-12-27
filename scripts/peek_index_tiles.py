# -*- coding: utf-8 -*-
"""Count nested tiles inside the homepage mega groups and the collections they link to."""
import io, json, re, collections

J = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\index.json.now",
                      encoding="utf-8"))

for k in ["collist_showcase_m1cOUN", "collist_brand_RtHanJ", "section_collections_list_q6CY83",
          "section_items_list_ieLDNU", "section_items_list_k9Pe4U"]:
    s = J["sections"][k]
    print("=" * 70)
    print(k, s.get("type"))
    for bid, blk in (s.get("blocks") or {}).items():
        print(" block", bid, blk.get("type"), "settings:", sorted((blk.get("settings") or {}).keys()))
        # nested blocks live under block["blocks"]
        nb = blk.get("blocks") or {}
        print("   nested blocks:", len(nb))
        if nb:
            types = collections.Counter(v.get("type") for v in nb.values())
            print("   nested types:", dict(types))
            refs = []
            for v in nb.values():
                refs += re.findall(r"shopify://collections/([a-z0-9\-]+)", json.dumps(v))
                if isinstance((v.get("settings") or {}).get("collection"), str):
                    refs.append(v["settings"]["collection"])
            print("   refs:", len(refs), "unique:", len(set(refs)))
            print("   sample:", list(dict.fromkeys(refs))[:14])
