# -*- utf-8 -*-
"""读 Shopify 后台政策原文（shopPolicies），确认真实配送/退货口径。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query {
  shop {
    shopPolicies { type body url }
  }
}
"""
d = gql(Q, {})
for p in d["shop"]["shopPolicies"]:
    body = re.sub(r"<[^>]+>", " ", p["body"] or "")
    body = re.sub(r"\s+", " ", body)
    print("==", p["type"], p["url"])
    for pat in [r"14", r"30[-\s]day", r"\$\s*\d", r"free shipping", r"minimum", r"business days"]:
        ms = list(re.finditer(pat, body, re.I))
        if ms:
            print("   [%s] %d 命中" % (pat, len(ms)))
            for m in ms[:3]:
                print("      ...", body[max(0, m.start() - 90):m.end() + 90].strip())
    print("   长度", len(body))
json.dump(d, open("dist/shop_policies.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
