# -*- utf-8 -*-
"""Fill missing article summaries from the article's own opening sentences (meta description source)."""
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


def sentences(html, limit=3):
    txt = re.sub(r"<[^>]+>", " ", html or "")
    txt = re.sub(r"&[a-z]+;", " ", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    # drop a leading heading-like fragment (no period in the first 60 chars)
    out = []
    for s in re.split(r"(?<=[.!?])\s+", txt):
        s = s.strip()
        if len(s) < 25:
            continue
        out.append(s)
        if len(out) >= limit:
            break
    return out


def build(body, cap=155):
    ss = sentences(body, limit=6)
    if not ss:
        # articles that open with a very short lead: take the first clean stretch of prose instead
        txt = re.sub(r"<[^>]+>", " ", body or "")
        txt = re.sub(r"&[a-z]+;", " ", txt)
        txt = re.sub(r"\s+", " ", txt).strip()
        if len(txt) < 40:
            return ""
        cut = txt[:cap]
        sp = cut.rfind(" ")
        return (cut[:sp] if sp > 40 else cut).rstrip(" ,;:-") + "."
    out = ""
    cut_used = False
    for s in ss:
        if not out:
            out = s
        elif len(out) + 1 + len(s) <= cap:
            out = out + " " + s
        else:
            room = cap - len(out) - 1
            if room >= 35:
                extra = s[:room]
                j = extra.rfind(", ")
                if j > 70:
                    extra = extra[:j]
                else:
                    extra = extra.rsplit(" ", 1)[0]
                out = out + " " + extra.rstrip(" ,;:-—")
                cut_used = True
            break
        if len(out) >= 120:
            break
    words = out.split()
    while words and words[-1].lower().strip(".,") in ("a", "an", "and", "or", "the", "of", "to", "in", "with",
                                                      "for", "by", "from", "on", "as", "at", "that", "when",
                                                      "which", "who", "where", "it", "they", "this", "these",
                                                      "those", "was", "were", "is", "are", "be", "but", "not",
                                                      "can", "could", "will", "would", "has", "have", "had",
                                                      "do", "does", "you're", "you'll", "—", "-"):
        words.pop()
    out = " ".join(words).rstrip(" ,;:-—")
    if cut_used:
        out += "…"
    elif out and out[-1] not in ".!?":
        out += "."
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = fetch_all()
    no = [r for r in rows if not (r.get("summary") or "").strip()]
    plan = []
    for r in no:
        s = build(r.get("body"))
        if s and len(s) >= 60:
            plan.append({"id": r["id"], "handle": r["handle"], "summary": s})
    print("no summary", len(no), "| candidate summaries", len(plan), "| skipped", len(no) - len(plan))
    for p in plan[:5]:
        print("  %-34s %s" % (p["handle"][:34], p["summary"]))
    io.open("dist/article_summary_plan.json", "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            r = gql(UPD, {"id": p["id"], "article": {"summary": p["summary"]}})
            got = r["articleUpdate"]["article"].get("summary") or ""
            ue = r["articleUpdate"]["userErrors"]
            if ue:
                return p["handle"], ue
            return p["handle"], None if got == p["summary"] else "MISMATCH"
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:100]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for h, ue in ex.map(one, plan):
            if ue:
                print("  ERR", h, ue); err += 1
            else:
                ok += 1
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
