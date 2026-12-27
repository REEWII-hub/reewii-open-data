# -*- utf-8 -*-
"""看 4 个长标题 + seasonal 描述缺失 + lighting-placement 正文开头。"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
{ pages(first: 5, query: "%s") { nodes { id handle title templateSuffix
    body bodySummary
    metafields(first: 20) { nodes { namespace key value } } } } }
"""
for h in ["seasonal", "bedroom-furniture-guide", "shop-by-style",
          "room-tour-mayas-sunlit-oakland-living-room",
          "room-tour-sam-alex-small-space-sectional", "lighting-placement"]:
    n = gql(Q % ("handle:" + h))["pages"]["nodes"][0]
    mfs = {m["namespace"] + "." + m["key"]: m["value"] for m in n["metafields"]["nodes"]}
    print("==", h, "| suffix:", n["templateSuffix"])
    print("  title_tag:", mfs.get("global.title_tag"))
    print("  desc_tag:", mfs.get("global.description_tag"))
    print("  body head:", re.sub(r"\s+", " ", (n["body"] or "")[:220]))
    print("  h1 in body:", n["body"].count("<h1") if n["body"] else 0)
