# -*- utf-8 -*-
"""Inspect an existing article: fields + metafields, to mirror for new posts."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) {
  articles(first: 1, query: $q) {
    nodes {
      id title handle isPublished publishedAt tags
      summary
      image { url altText }
      author { name }
      blog { handle title }
      metafields(first: 20) { nodes { namespace key type value } }
    }
  }
}"""
h = sys.argv[1] if len(sys.argv) > 1 else "how-to-arrange-living-room-furniture"
a = gql(Q, {"q": "handle:%s" % h})["articles"]["nodes"][0]
for k in ("id", "title", "handle", "isPublished", "publishedAt", "tags", "blog", "author"):
    print(k, ":", a.get(k))
print("summary:", (a.get("summary") or "")[:120])
for m in a["metafields"]["nodes"]:
    v = m["value"]
    print("  meta %s.%s (%s) %d chars: %s" % (m["namespace"], m["key"], m["type"], len(v or ""), (v or "")[:100].replace("\n", " ")))
