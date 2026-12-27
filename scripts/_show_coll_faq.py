# -*- utf-8 -*-
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query { collections(first: 1, query: "handle:%s") { nodes { handle title metafield(namespace: "custom", key: "faq_json") { value } metafield2: metafield(namespace: "custom", key: "answer_block") { value } } } }""" % sys.argv[1]
d = gql(Q, {})["collections"]["nodes"][0]
print("###", d["handle"], "|", d["title"])
print("FAQ:", (d["metafield"]["value"] or "")[:1200])
print("AB:", (d["metafield2"]["value"] or "")[:400])
