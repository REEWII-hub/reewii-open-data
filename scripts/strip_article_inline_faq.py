# -*- utf-8 -*-
"""Remove the inline FAQ block from article bodies (visible FAQ now comes from custom.faq_json),
and for articles that only had the inline block, lift the Q&A into custom.faq_json first."""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle body metafield(namespace: "custom", key: "faq_json") { value } } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle } userErrors { field message } } }"""

H2 = re.compile(r"(?is)<h2[^>]*>\s*([^<]*(?:frequently asked|questions people ask|faq)[^<]*)\s*</h2>")


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&nbsp;", " ", s)
    s = re.sub(r"&amp;", "&", s)
    return re.sub(r"\s+", " ", s).strip()


def split_block(body):
    """Return (new_body, pairs) or (None, None) when no inline FAQ h2 is found."""
    m = H2.search(body)
    if not m:
        return None, None
    start = m.start()
    nxt = re.search(r"(?is)<h2[^>]*>", body[m.end():])
    end = m.end() + nxt.start() if nxt else len(body)
    seg = body[m.end():end]
    pairs = []
    for qm in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>\s*(.*?)(?=<h3|$)", seg):
        q = strip_tags(qm.group(1))
        a = strip_tags(qm.group(2))
        if q and a and len(a) > 40:
            pairs.append({"q": q.rstrip(".") + ("" if q.strip().endswith("?") else "?"), "a": a})
    if not pairs:
        return None, None
    new_body = body[:start] + body[end:]
    return re.sub(r"\n{3,}", "\n\n", new_body).strip(), pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    rows = fetch_all()
    plan = []
    for r in rows:
        new_body, pairs = split_block(r.get("body") or "")
        if not new_body:
            continue
        mf = (r.get("metafield") or {}).get("value")
        plan.append({"id": r["id"], "handle": r["handle"], "new_body": new_body,
                     "pairs": pairs, "had_mf": bool(mf)})
    need_mf = [p for p in plan if not p["had_mf"]]
    print("inline FAQ blocks to strip:", len(plan), "| of which need faq_json written:", len(need_mf))
    for p in plan[:5]:
        print("  %-40s pairs=%d mf=%s body %d -> %d" % (p["handle"][:40], len(p["pairs"]), p["had_mf"], 0, len(p["new_body"])))
    json.dump([{k: v for k, v in p.items()} for p in plan],
              open("dist/article_inline_faq_strip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not a.apply:
        print("dry run")
        return
    if a.limit:
        plan = plan[: a.limit]
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        art = {"body": p["new_body"]}
        if not p["had_mf"]:
            art["metafields"] = [{"namespace": "custom", "key": "faq_json",
                                  "value": json.dumps(p["pairs"], ensure_ascii=False), "type": "json"}]
        try:
            r = gql(UPD, {"id": p["id"], "article": art})
            return p["handle"], r["articleUpdate"]["userErrors"]
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:100]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("stripped", ok, "errors", err)


if __name__ == "__main__":
    main()
