# -*- coding: utf-8 -*-
"""从线上重新读 catalog / dataset metafield，校验条目数与关键字段，并把快照刷新为线上真值。"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

SNAP = os.path.join(ROOT, "theme_snapshot")
Q = """
query($id: ID!) {
  page(id: $id) {
    handle
    metafields(first: 30, namespace: "custom") { nodes { key type value } }
  }
}
"""
TABLE_COUNT = 25

for handle, gid in (("open-data", "gid://shopify/Page/173418971430"),
                    ("lighting-placement", "gid://shopify/Page/173705429286")):
    p = gql(Q, {"id": gid})["page"]
    for mf in p["metafields"]["nodes"]:
        if mf["key"] in ("catalog_json", "dataset_json", "faq_json"):
            obj = json.loads(mf["value"])
            pth = os.path.join(SNAP, "%s__%s.json" % (handle, mf["key"]))
            with io.open(pth, "w", encoding="utf-8") as f:
                io.io if False else f.write(json.dumps(obj, ensure_ascii=False, indent=2))
            print("[%s] %s saved (%d chars)" % (handle, mf["key"], len(mf["value"])))
            if mf["key"] == "catalog_json":
                ds = obj.get("dataset", [])
                print("   entries:", len(ds), "unique urls:",
                      len({d["url"] for d in ds}))
                print("   datePublished:", obj.get("datePublished"),
                      "dateModified:", obj.get("dateModified"))
                print("   ok:", len(ds) == TABLE_COUNT == len({d["url"] for d in ds}))
            if mf["key"] == "dataset_json":
                for k in ("name", "version", "license", "datePublished", "dateModified",
                          "identifier", "distribution"):
                    v = obj.get(k)
                    print("   %-14s %s" % (k, (str(v)[:90] if not isinstance(v, list)
                                              else "%d entries" % len(v))))
