# -*- utf-8 -*-
"""Check enable_microdata_schema on every collection template that has a faq section."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILES = """query($id: ID!, $after: String) { theme(id: $id) { files(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } } }"""
BODY = """query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""

names, after, has = [], None, True
while has:
    d = gql(FILES, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
coll = sorted([n for n in names if n.startswith("templates/collection.") and n.endswith(".json")])

for i in range(0, len(coll), 8):
    for n in gql(BODY, {"id": THEME, "names": coll[i:i + 8]})["theme"]["files"]["nodes"]:
        t = n["body"]["content"]
        b = t[t.index("*/") + 2:] if t.lstrip().startswith("/*") else t
        j = json.loads(b)
        for sid, s in j.get("sections", {}).items():
            if s.get("type") == "faq":
                st = s.get("settings") or {}
                print("%-44s %-10s schema=%s heading=%s" % (n["filename"].replace("templates/collection.", "").replace(".json", ""), sid[:10],
                                                            st.get("enable_microdata_schema"), st.get("heading")))
