# -*- coding: utf-8 -*-
"""Dump settings of the product-heavy homepage sections."""
import io, json

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\index.json.now"
tpl = json.load(io.open(P, encoding="utf-8"))
want = ["promotional_collections_yuKzog", "highlight_cNM2BA", "productcomp_3ntPur",
        "featcol_6va5Te", "featured_collections_hKFfTF",
        "section_items_list_k9Pe4U", "section_items_list_ieLDNU",
        "collist_showcase_m1cOUN", "collist_brand_RtHanJ", "section_collections_list_q6CY83",
        "promogrid_1FSyJg", "promotion_grid_MJeYb9"]
for sid in want:
    s = tpl["sections"].get(sid) or {}
    print("=" * 78)
    print(sid, "| type:", s.get("type"))
    st = s.get("settings") or {}
    slim = {k: v for k, v in st.items() if not isinstance(v, (dict, list)) and v not in ("", None, False)}
    print("  settings:", json.dumps(slim, ensure_ascii=False)[:700])
    for bid, bl in (s.get("blocks") or {}).items():
        if bl.get("type") in ("shopify://apps/",):
            continue
        bs = bl.get("settings") or {}
        keep = {k: v for k, v in bs.items() if not isinstance(v, (dict, list)) and v not in ("", None, False)}
        print("   block %-16s %-28s %s" % (bid, bl.get("type"), json.dumps(keep, ensure_ascii=False)[:220]))
