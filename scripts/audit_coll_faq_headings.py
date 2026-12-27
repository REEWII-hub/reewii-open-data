# -*- utf-8 -*-
"""Audit every collection template's FAQ heading against the template handle / collection titles."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"

FILES = """query($id: ID!, $after: String) { theme(id: $id) { files(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } } }"""
BODY = """query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""

names, after, has = [], None, True
while has:
    d = gql(FILES, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]
    has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
coll = sorted([n for n in names if n.startswith("templates/collection.") and n.endswith(".json")])
sys.stdout.write("collection templates: %d\n" % len(coll))

rows = []
for i in range(0, len(coll), 8):
    d = gql(BODY, {"id": THEME, "names": coll[i:i + 8]})["theme"]["files"]["nodes"]
    for n in d:
        t = n["body"]["content"]
        b = t[t.index("*/") + 2:] if t.lstrip().startswith("/*") else t
        try:
            j = json.loads(b)
        except Exception as e:
            sys.stdout.write("JSON FAIL %s: %s\n" % (n["filename"], e)); continue
        hs = []
        for sid, s in j.get("sections", {}).items():
            st = (s.get("settings") or {})
            if s.get("type") == "faq" or st.get("heading"):
                h = st.get("heading", "")
                if h.lower().startswith("faq"):
                    hs.append(h)
        rows.append((n["filename"].replace("templates/collection.", "").replace(".json", ""), hs))

for h, hs in rows:
    if not hs:
        sys.stdout.write("%-32s no-faq-heading\n" % h)
        continue
    bad = [x for x in hs if h.replace("-", " ").split()[0].lower() not in x.lower().replace("\u00a0", " ")]
    sys.stdout.write("%-32s %s %s\n" % (h, hs, "  <== CHECK" if bad else ""))
