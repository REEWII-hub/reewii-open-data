from _shop_api import gql
Q = """query($q:String!){products(first:3, query:$q){nodes{handle title seo{title description} updatedAt}}}"""
for q in ['handle:marquee-letters-3ft-3000k', 'handle:white-4-shelves-storage-cabinet', 'handle:8ft-x-4ft-outdoor-metal-storage-shed-with-metal']:
    d = gql(Q, {"q": q})["products"]["nodes"]
    for n in d:
        print(q[:34], "|", n["handle"][:40], "| title=", repr(n["title"][:34]),
              "| seo.title=", repr((n["seo"]["title"] or "")[:50]), "| upd=", n["updatedAt"])
