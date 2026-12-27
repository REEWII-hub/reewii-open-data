# -*- utf-8 -*-
"""列出主题 812 个文件里与 collection/answer/faq 相关的文件名，定位集合页 FAQ 生成源。"""
import io, json, sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

Q = """query($after:String){ theme(id:"gid://shopify/OnlineStoreTheme/192958988582"){
  files(first:250, after:$after){ pageInfo{hasNextPage endCursor} nodes{ filename size } } } }"""
names, after = [], None
while True:
    d = gql(Q, {"after": after})["theme"]["files"]
    names += [(n["filename"], n.get("size")) for n in d["nodes"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
json.dump(names, io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\theme_files_all.json",
                         "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("files:", len(names))
for f, s in names:
    low = f.lower()
    if any(k in low for k in ("collection", "answer", "faq", "schema")):
        print("  %-58s %s" % (f, s))
