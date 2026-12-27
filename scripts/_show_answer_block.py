# -*- utf-8 -*-
"""Print answer_block for selected collections."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { handle metafield(namespace: "custom", key: "answer_block") { value } metafield_note: metafield(namespace: "custom", key: "answer_note") { value } } } }"""
for h in sys.argv[1:]:
    c = gql(Q, {"q": "handle:" + h})["collections"]["nodes"][0]
    print("=" + h)
    print((((c.get("metafield") or {}).get("value")) or "NONE")[:400])
    print("-- note:", (((c.get("metafield_note") or {}).get("value")) or "NONE")[:180])
