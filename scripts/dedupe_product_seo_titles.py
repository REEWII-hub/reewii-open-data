# -*- utf-8 -*-
"""Give duplicate product SEO titles a distinguishing tail, and derive titles only for products that have none.

Design decisions (learned the hard way):
  · never rewrite a curated, unique seo title — the feed's raw product titles are messier than what
    the team already wrote;
  · for duplicates keep the existing title verbatim and append a real attribute (variant option value
    first, then a colour/size word from the handle) — "Queen Bed 5-pc Set" + " - White" reads fine,
    "+ 3" does not;
  · if no readable attribute exists, leave the row alone and report it (same-config duplicates are a
    merchandise decision, not an SEO rewrite);
  · for missing titles derive from the product title, trimmed only when it exceeds 70 chars.
"""
import argparse, html, io, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title seo { title description } variants(first: 3) { nodes { selectedOptions { name value } } } } } }"""
# NOTE: a productUpdate that touches only one seo field CLEARS the other one (verified: writing
# seo.description alone empties seo.title). So every seo write must carry both fields.
UPD = """mutation($id: ID!, $t: String!, $d: String!) {
  productUpdate(product: {id: $id, seo: {title: $t, description: $d}}) {
  product { handle seo { title } } userErrors { field message } } }"""
UPD_T = """mutation($id: ID!, $t: String!) {
  productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { handle seo { title } } userErrors { field message } } }"""
CACHE = "dist/products_snapshot.json"
MAXLEN = 70
DANGLING = {"with", "and", "for", "in", "of", "to", "the", "a", "an", "or", "on", "by", "from"}
SKUISH = re.compile(r"^(b0[0-9a-z]{7,}|[a-z]?[0-9]{6,}|[a-z]{4}[0-9]{4,}|[a-z]{1,2}[0-9a-z]*[0-9]{3,})$")
STOP_TAIL = {"set", "sets", "piece", "pcs", "pack", "count", "inch", "inches", "ft"}
STOP_T = {"with", "and", "for", "the", "of", "to", "in", "on", "new", "only", "style", "item", "product",
          "piece", "pack", "plus", "set", "sets", "reewii", "same", "sku", "version", "size", "type"}
FEATURE_NEG = {"large", "small", "medium", "blackupgraded", "upgraded"}  # adjectives that read badly alone
ADJ_ONLY = {"light", "dark", "deep", "tall", "short", "small", "medium", "large", "wide", "narrow",
            "slim", "matte", "glossy", "modern", "industrial", "vintage", "rustic", "faux", "other", "default"}
ALLOW_HEAD = set("""gray grey black white beige brown tan blue navy green sage red pink purple gold silver rose chrome
brass bronze copper walnut oak pine maple birch wood wooden metal steel iron velvet linen cotton leather fabric
faux rattan wicker glass marble stone ceramic matte glossy queen king twin full california cal small medium large
xl xs mini light dark""".split())
DIM_RE = re.compile(r"^[0-9]+(\.?[0-9]+)?\s*(x|[0-9.]+\s*)?(ft|in|inch|inches|cm|mm|\")?", re.I)
VOCAB = set("""gray grey black white beige brown tan blue navy green sage red pink purple gold silver rose chrome
brass bronze copper walnut oak pine maple birch wood wooden metal steel iron velvet linen cotton leather fabric
faux rattan wicker glass marble stone ceramic matte glossy rustic modern industrial vintage queen king twin full
small medium large xl xs mini round square oval rectangular slim wide narrow light dark deep tall short""".split())


def sanitize(t):
    """Shopify silently nulls a seo title that carries several quote marks; spell them out instead."""
    t = t.replace('"', " in").replace("\u201d", " in").replace("\u201c", " in").replace("\u2033", " in")
    t = t.replace("''", " in").replace("\u2019", "'").replace("\u2018", "'")
    t = re.sub(r"\bin\s+in\b", "in", t)
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+(x)\s+", r" x ", t)
    return t


def cap(t, n=MAXLEN):
    t = re.sub(r"\s+", " ", t).strip(" ,-|:")
    if len(t) > n:
        cut = t[:n]
        j = cut.rfind(", ")
        if j > 30:
            cut = cut[:j]
        else:
            sp = cut.rfind(" ")
            cut = cut[:sp] if sp > 30 else cut
        t = cut
    words = t.split()
    while words and words[-1].lower() in DANGLING:
        words.pop()
    return sanitize(" ".join(words).strip(" ,-|:"))


def base_title(title, n=62):
    t = html.unescape(title or "")
    t = re.sub(r"\s*[|–-]\s*(reewii|reewii\.com)\s*$", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t).strip()
    return cap(t, n)


def clean_tail(v):
    v = re.sub(r"\s+", " ", v or "").strip()
    v = v.strip(" +,;/|:-")
    if re.search(r"[0-9]", v) and re.search(r"[A-Za-z]", v) and len(re.findall(r"\w+", v)) == 1:
        return ""                                  # one alphanumeric code = SKU / supplier ref, not an attribute
    if not re.search(r"[A-Za-z]", v) and not re.fullmatch(r"[0-9. ]{1,10}", v):
        return ""
    if len(re.findall(r"\w+", v)) == 1 and v.lower() in ADJ_ONLY:
        return ""                                  # "Light", "Large" alone say nothing
    if len(v) > 20:
        v = v.rsplit(" ", 1)[0].strip(" +,;/|:-")
    if v.lower() in ADJ_ONLY:
        return ""
    first = re.findall(r"\w+", v.lower())[0]
    if first not in ALLOW_HEAD and not DIM_RE.match(v):
        return ""                                  # "Round", "Style A": not a checkable attribute
    return v


def variant_tail(r, title):
    for v in ((r.get("variants") or {}).get("nodes") or [])[:3]:
        for opt in v.get("selectedOptions") or []:
            val = clean_tail(opt.get("value") or "")
            if not val or val.lower() in title.lower():
                continue
            words = re.findall(r"\w+", val.lower())
            if any(w in VOCAB for w in words) or re.search(r"[0-9]", val):
                return val
    return ""


def handle_tail(handle, title):
    for s in reversed([s for s in handle.split("-") if s]):
        if SKUISH.match(s) or s.lower() in STOP_TAIL or len(s) < 2:
            continue
        words = re.findall(r"\w+", s.lower())
        if any(w in VOCAB for w in words) and not any(w in title.lower() for w in words):
            return clean_tail(s.replace("_", " ").title())
    return ""


def tail_for(r, title):
    return variant_tail(r, title) or handle_tail(r["handle"], title)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    if os.path.exists(CACHE) and not a.refresh:
        rows = json.loads(io.open(CACHE, encoding="utf-8").read())
        print("products from cache", len(rows))
    else:
        rows, after, has = [], None, True
        while has:
            d = gql(Q, {"after": after})["products"]
            rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
        io.open(CACHE, "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))
        print("products fetched", len(rows))
    for r in rows:
        r["seo"] = r.get("seo") or {}

    by_cur = collections.defaultdict(list)
    for r in rows:
        cur = (r["seo"].get("title") or "").strip().lower()
        if cur:
            by_cur[cur].append(r)
    dups = [v for v in by_cur.values() if len(v) > 1]
    print("duplicate-title groups", len(dups), "| products in them", sum(len(v) for v in dups))

    plan, skipped = [], []
    # 1) duplicates: keep the title, add a real attribute (one distinct result per group)
    for group in dups:
        toks = {}
        for r in group:
            clean = []
            for t in re.split(r"[-_ ]+", r["handle"].lower()):
                t = re.sub(r"(b|w|p|s|h)[0-9a-z]{4,}$", "", t)
                t = re.sub(r"[0-9]{4,}$", "", t).strip()
                if t:
                    clean.append(t)
            toks[r["id"]] = [t for t in clean if t]
        common = set.intersection(*[set(v) for v in toks.values()]) if toks else set()
        seen_new = set()
        for r in group:
            old = (r["seo"].get("title") or "").strip()
            taken = False
            tails = [variant_tail(r, old), handle_tail(r["handle"], old)]
            for tail in [t for t in tails if t]:
                m = re.match(r"(.*?)\s*\| REEWII$", old)
                if m:                                  # keep the brand suffix last: "Title - White | REEWII"
                    head = m.group(1).strip(" ,-|")
                    cand = sanitize(head + " - " + tail + " | REEWII")
                else:
                    cand = sanitize(old + " - " + tail)
                if len(cand) > MAXLEN or cand.lower() == old.lower() or cand.lower() in seen_new:
                    continue
                seen_new.add(cand.lower())
                plan.append({"id": r["id"], "handle": r["handle"], "old": old, "new": cand,
                             "kind": "dup+attr", "ptitle": r.get("title") or "",
                             "desc": r["seo"].get("description") or ""})
                taken = True
                break
            if not taken:
                skipped.append((r["handle"], "dup, no distinct readable attribute"))
    # 2) missing titles: derive from the product title
    used = {p["new"].lower() for p in plan} | {k for k, v in by_cur.items() if len(v) == 1}
    for r in rows:
        if (r["seo"].get("title") or "").strip():
            continue
        cand = base_title(r.get("title") or r["handle"].replace("-", " ").title())
        if len(cand) < 12:
            skipped.append((r["handle"], "short product title")); continue
        if cand.lower() in used:
            tail = tail_for(r, cand)
            cand2 = (cand + " - " + tail) if tail else ""
            if not cand2 or len(cand2) > MAXLEN or cand2.lower() in used:
                skipped.append((r["handle"], "missing, cannot differentiate")); continue
            cand = cand2
        used.add(cand.lower())
        plan.append({"id": r["id"], "handle": r["handle"], "old": "", "new": cand,
                     "kind": "missing", "ptitle": r.get("title") or "",
                     "desc": r["seo"].get("description") or ""})

    print("plan", len(plan), "| of which dup+attr", sum(1 for p in plan if p["kind"] == "dup+attr"),
          "| missing", sum(1 for p in plan if p["kind"] == "missing"), "| skipped", len(skipped))
    for p in plan[:8]:
        print("  %-30s [%s]\n     old: %s\n     new: %s" % (p["handle"][:30], p["kind"], p["old"][:64], p["new"]))
    io.open("dist/product_seo_title_plan.json", "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))
    io.open("dist/product_seo_title_skipped.json", "w", encoding="utf-8").write(json.dumps(skipped, ensure_ascii=False, indent=1))
    if not a.apply:
        print("dry run")
        return
    from concurrent.futures import ThreadPoolExecutor
    def one(p):
        try:
            d = (p.get("desc") or "").strip()
            r = (gql(UPD, {"id": p["id"], "t": p["new"], "d": d}) if d else gql(UPD_T, {"id": p["id"], "t": p["new"]}))
            if r["productUpdate"]["userErrors"]:
                return p["handle"], r["productUpdate"]["userErrors"]
            if (r["productUpdate"]["product"]["seo"]["title"] or "") != p["new"]:
                return p["handle"], "NULLED"
            return p["handle"], None
        except Exception as e:
            return p["handle"], "EXC %s" % str(e)[:80]
    ok = err = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, (h, ue) in enumerate(ex.map(one, plan), 1):
            if ue:
                print("  ERR", h, str(ue)[:90]); err += 1
            else:
                ok += 1
            if i % 300 == 0:
                print("  ... %d/%d ok %d err %d" % (i, len(plan), ok, err))
    print("updated", ok, "errors", err)


if __name__ == "__main__":
    main()
