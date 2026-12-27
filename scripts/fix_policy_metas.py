# -*- utf-8 -*-
"""统一 7 个页面 meta description + 1 个 title_tag 到现行配送/退货口径。
用法： python scripts\fix_policy_metas.py [--apply]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

APPLY = "--apply" in sys.argv

Q = """
query($q: String!) {
  pages(first: 3, query: $q) {
    nodes { id handle title
      metafields(first: 5, keys: ["global.description_tag", "global.title_tag"]) { nodes { key value } }
    }
  }
}
"""
MUT = """
mutation($mfs: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $mfs) {
    metafields { key value }
    userErrors { field message }
  }
}
"""

FIX = {
    "about-us": {
        "description_tag": "Learn about ReeWii, a US-based online furniture and home decor retailer. Free shipping on every order with no minimum, 30-day returns and a 1-year warranty.",
    },
    "about": {
        "description_tag": "ReeWii is an online furniture and home decor store for every room: living room, bedroom, dining, office and patio. Free shipping on every order, 30-day returns.",
    },
    "help-center": {
        "description_tag": "ReeWii Help Center: delivery times, 30-day returns, payment methods, assembly, warranty, free swatches and trade orders.",
    },
    "help-center-returns": {
        "title_tag": "Returns & Exchanges | ReeWii 30-Day Return Policy",
        "description_tag": "Return or exchange most ReeWii items within 30 days of delivery. Free first exchange and a one-year warranty.",
    },
    "faq": {
        "description_tag": "Answers to the most common ReeWii questions: delivery times, 30-day returns, free exchanges, payment methods, assembly and warranty.",
    },
    "refund-policy": {
        "description_tag": "ReeWii refund and return policy: 30-day returns, how to start a return, refund timing, return shipping costs and what cannot be returned.",
    },
    "shipping-policy": {
        "description_tag": "ReeWii shipping policy: 1-3 business day processing, 3-7 day delivery, free shipping on every order with no minimum, and large-item delivery.",
    },
}

inputs, report = [], []
for handle, fields in FIX.items():
    nodes = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"]
    if not nodes:
        print("!! 页面不存在", handle)
        continue
    n = nodes[0]
    cur = {m["key"].split(".")[-1]: m["value"] for m in n["metafields"]["nodes"]}
    for field, new in fields.items():
        old = cur.get(field)
        report.append({"handle": handle, "field": field, "old": old, "new": new})
        if old == new:
            print("= 已一致", handle, field)
            continue
        print("- %-22s %-15s\n   旧: %s\n   新: %s" % (handle, field, old, new))
        inputs.append({"ownerId": n["id"], "namespace": "global", "key": field,
                       "type": "single_line_text_field", "value": new})

json.dump(report, open("dist/policy_meta_fix_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n待写 %d 个字段" % len(inputs))

if APPLY and inputs:
    r = gql(MUT, {"mfs": inputs})["metafieldsSet"]
    print("userErrors:", r["userErrors"])
    for m in r["metafields"]:
        print("   写入", m["key"], "=>", m["value"][:90])
elif inputs:
    print("（演练模式，未写入；加 --apply 生效）")
