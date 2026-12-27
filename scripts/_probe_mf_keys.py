# -*- utf-8 -*-
"""试几种 keys 写法，确认 Page metafields 过滤用法。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PID = "gid://shopify/Page/168260927782"
for label, argstr in [
    ("all", "first: 20"),
    ("ns+key", 'first: 5, namespace: "global", key: "description_tag"'),
    ("keys-dotted", 'first: 5, keys: ["global.description_tag"]'),
    ("keys-plain", 'first: 5, keys: ["description_tag"]'),
]:
    Q = 'query { page(id: "%s") { handle metafields(%s) { nodes { namespace key value } } } }' % (PID, argstr)
    try:
        d = gql(Q, {})
        nodes = d["page"]["metafields"]["nodes"]
        print(label, "->", len(nodes), [(n["namespace"], n["key"], (n["value"] or "")[:60]) for n in nodes])
    except Exception as e:
        print(label, "ERR", str(e)[:160])
