# -*- utf-8 -*-
"""Fix collection SEO descriptions that exceed 155 chars or duplicate another collection.

Builds a description from the collection's own title + its answer_block first sentence,
so every rewritten description stays category-specific. --apply to write.
"""
import argparse, hashlib, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) {
  collections(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { handle title seo { title description }
            ab: metafield(namespace: "custom", key: "answer_block") { value } }
  }
}"""
Q_ONE = """query($handle: String!) { collectionByHandle(handle: $handle) { handle title id } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) { collection { handle } userErrors { field message } } }"""


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["collections"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def clean(s):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    return s


def first_sentence(txt, cap=95):
    txt = clean(txt)
    txt = re.sub(r"^Inches unless stated,.*?Source:.*?;", "", txt)
    m = re.match(r"(.+?[.!?])(\s|$)", txt)
    s = m.group(1) if m else txt
    if len(s) > cap:
        cut = s[:cap].rsplit(" ", 1)[0].rstrip(",;:- ")
        s = cut + "."
    return s


def build(c):
    title = clean(c["title"])
    ab = clean((c.get("ab") or {}).get("value"))
    fact = first_sentence(ab) if ab else ""
    tail = "Free US shipping, 30-day returns."
    if fact and len(fact) < 80:
        cand = "%s %s %s" % (title, fact, tail)
    else:
        cand = "%s %s" % (title, tail)
    if len(cand) > 155:
        # drop the fact, keep title + tail, then trim title
        cand = "%s %s" % (title, tail)
        if len(cand) > 155:
            cand = title[: 155 - len(tail) - 1].rstrip() + " " + tail
    return cand[:155]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = fetch_all()
    mt = {}
    for c in rows:
        d = clean((c.get("seo") or {}).get("description"))
        mt.setdefault(hashlib.md5(d.encode()).hexdigest(), []).append(c)

    targets = []
    seen = set()
    for c in rows:
        d = clean((c.get("seo") or {}).get("description"))
        if len(d) > 155 and c["handle"] not in seen:
            targets.append(c); seen.add(c["handle"])
    for h, group in mt.items():
        if len(group) > 1:
            # keep the first as-is, rewrite the rest
            for c in group[1:]:
                if c["handle"] not in seen:
                    targets.append(c); seen.add(c["handle"])

    out = []
    for c in targets:
        newd = build(c)
        old = clean((c.get("seo") or {}).get("description"))
        out.append({"handle": c["handle"], "title": c["title"], "old_len": len(old),
                    "new": newd, "new_len": len(newd)})
    io.open("dist/coll_seo_desc_fix.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
    print("targets", len(out))
    for r in out[:8]:
        print("  %-34s %3d -> %3d | %s" % (r["handle"][:34], r["old_len"], r["new_len"], r["new"][:150]))

    if not a.apply:
        print("dry run; pass --apply to write")
        return
    ok = bad = 0
    for r in out:
        q = """query($h: String!) { collections(first: 1, query: $h) { nodes { id } } }"""
        nodes = gql(q, {"h": "handle:" + r["handle"]})["collections"]["nodes"]
        if not nodes:
            print("  MISS", r["handle"]); bad += 1; continue
        res = gql(UPD, {"input": {"id": nodes[0]["id"], "seo": {"description": r["new"]}}})
        ue = res["collectionUpdate"]["userErrors"]
        if ue:
            print("  ERR", r["handle"], ue); bad += 1
        else:
            ok += 1
    print("updated", ok, "failed", bad)


if __name__ == "__main__":
    main()
