# -*- utf-8 -*-
"""Rename the legacy template FAQ headings to 'X buying notes' so each collection has one FAQ block."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILES = """query($id: ID!, $after: String) { theme(id: $id) { files(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { filename } } } }"""
PUSH = """mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) { themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } userErrors { filename message } } }"""
BODY = """query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""

names, after, has = [], None, True
while has:
    d = gql(FILES, {"id": THEME, "after": after})["theme"]["files"]
    names += [n["filename"] for n in d["nodes"]]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
coll = sorted([n for n in names if n.startswith("templates/collection.") and n.endswith(".json")])

for i in range(0, len(coll), 6):
    batch = gql(BODY, {"id": THEME, "names": coll[i:i + 6]})["theme"]["files"]["nodes"]
    ups = []
    for n in batch:
        t = n["body"]["content"]
        head = t[:t.index("*/") + 2] if t.lstrip().startswith("/*") else ""
        j = json.loads(t[len(head):])
        changed = False
        for sid, s in j.get("sections", {}).items():
            if s.get("type") != "faq":
                continue
            st = s.get("settings") or {}
            h = (st.get("heading") or "").replace("\u00a0", " ").strip()
            if h.lower().startswith("faq for "):
                label = h[8:].strip()
                st["heading"] = "%s buying notes" % label
                changed = True
        if changed:
            ups.append({"filename": n["filename"], "body": {"type": "TEXT", "value": head + json.dumps(j, ensure_ascii=False)}})
    if ups:
        r = gql(PUSH, {"themeId": THEME, "files": ups})["themeFilesUpsert"]
        print("pushed %d | userErrors %s" % (len(ups), r["userErrors"]))
