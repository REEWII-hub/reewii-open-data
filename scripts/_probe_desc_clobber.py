import io, json
from _shop_api import gql
H = "white-4-shelves-storage-cabinet"
Q = """query($id:ID!){product(id:$id){handle title seo{title description} updatedAt}}"""
M = """mutation($id:ID!, $d:String!){productUpdate(product:{id:$id, seo:{description:$d}}){userErrors{field message} product{seo{title description}}}}"""
d = gql("""query($q:String!){products(first:1, query:$q){nodes{id handle title seo{title description}}}}""",
        {"q": "handle:" + H})["products"]["nodes"][0]
print("before: seo.title=%r  desc_len=%d" % ((d["seo"]["title"] or "")[:44], len(d["seo"]["description"] or "")))
r = gql(M, {"id": d["id"], "d": d["seo"]["description"] or ""})["productUpdate"]
print("userErrors", r["userErrors"])
print("after : seo.title=%r desc_len=%d" % ((r["product"]["seo"]["title"] or "")[:44], len(r["product"]["seo"]["description"] or "")))
