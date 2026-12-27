# -*- utf-8 -*-
"""Clean up article summaries that contain HTML, a swallowed heading, or run past 155 characters."""
import argparse, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title summary body } } }"""
UPD = """mutation($id: ID!, $article: ArticleUpdateInput!) { articleUpdate(id: $id, article: $article) {
  article { handle summary } userErrors { field message } } }"""


def fetch_all():
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["articles"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    return rows


def first_paragraph(body):
    m = re.search(r"<p[^>]*>(.*?)</p>", body or "", re.S | re.I)
    return m.group(1) if m else (body or "")


def clean(html, cap=155):
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = re.sub(r"&[a-z]+;", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    ss = [s.strip() for s in re.split(r"(?<=[.!?])\s+", txt) if len(s.strip()) >= 25]
    if not ss:
        return ""
    out = ss[0]
    if len(ss) > 1 and len(out) + len(ss[1]) + 1 <= cap:
        out = out + " " + ss[1]
    if len(out) > cap:
        cut = out[:cap]
        j = cut.rfind(", ")
        out = (cut[:j] if j > 90 else cut.rsplit(" ", 1)[0]).rstrip(" ,;:") + "."
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = fetch_all()
    plan = []
    for r in rows:
        cur = (r.get("summary") or "").strip()
        if not cur:
            continue
        new = clean(first_paragraph(r.get("body")))
        if not new or len(new) < 90 or not new.endswith((".", "!", "?")):
            continue
        plain_old = re.sub(r"<[^>]+>", " ", cur)
        plain_old = re.sub(r"&[a-z]+;", " ", plain_old)
        plain_old = re.sub(r"\s+", " ", plain_old).strip()
        if plain_old == new:
            continue
        head = plain_old[:70]
        reasons = []
        if "<" in cur or "&" in cur:
            reasons.append("html")
        if not reasons:
            continue
        plan.append({"id": r["id"], "handle": r["handle"], "old": cur[:100], "new": new, "why": ",".join(reasons)})
    print("targets", len(plan))
    for p in plan[:8]:
        print("  %-32s [%s]\n     old: %s\n     new: %s" % (p["handle"][:32], p["why"], p["old"][:110], p["new"][:110]))
    io.open("dist/article_summary_cleanup.json", "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))
    if not a.apply:
        print("dry run")
        return
    ok = err = 0
    for p in plan:
        try:
            r = gql(UPD, {"id": p["id"], "article": {"summary": p["new"]}})
            ue = r["articleUpdate"]["userErrors"]
            if ue:
                print("  ERR", p["handle"], ue); err += 1
            else:
                ok += 1
        except Exception as e:
            print("  EXC", p["handle"], str(e)[:70]); err += 1
    print("fixed", ok, "errors", err)


if __name__ == "__main__":
    main()
