# -*- utf-8 -*-
"""Fill product seo.description: derive a 150-char summary from the product's own prose.

  python scripts\\fill_product_seo_desc.py            # dry run, prints samples + plan size
  python scripts\\fill_product_seo_desc.py --apply    # threaded writes
"""
import argparse, collections, html, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

CACHE = "dist/products_desc_snapshot.json"
Q = """query($after: String) { products(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title seo { title description } descriptionHtml variants(first: 3) { nodes { selectedOptions { name value } } } } } }"""
# A productUpdate touching a single seo field CLEARS the other one (verified: writing seo.description
# alone emptied seo.title). Keep both fields in the mutation; the title is re-sent verbatim.
UPD = """mutation($id: ID!, $d: String!, $t: String!) { productUpdate(product: {id: $id, seo: {description: $d, title: $t}}) {
  product { seo { title description } } userErrors { field message } } }"""
UPD_D = """mutation($id: ID!, $d: String!) { productUpdate(product: {id: $id, seo: {description: $d}}) {
  product { seo { description } } userErrors { field message } } }"""
TAIL = "Shop REEWII: free US shipping, 30-day returns."
PLACEHOLDER = "the product is built for everyday home use"
DANGLING = {"with", "and", "for", "in", "of", "to", "the", "a", "an", "or", "on", "by", "from", "that", "which"}


def plain(h):
    t = html.unescape(re.sub(r"<[^>]+>", " ", h or ""))
    t = t.replace("\u00a0", " ").replace("\u200b", "")
    t = re.sub(r"\s+", " ", t).strip()
    for _ in range(4):                                   # drop scrape artefacts: "About this item 1.Slim …"
        new = re.sub(r"^(about this item|product highlights|highlights|features|description|specifications|"
                     r"product description|key features|details)\s*:?\s*", "", t, flags=re.I)
        new = re.sub(r"^(\d{1,2}[.)]\s*|[•\-*]\s*)+", "", new)
        if new == t:
            break
        t = new.strip()
    return t


def body_of(t, limit=118):
    t = re.sub(r"\s+", " ", t).strip(" ,;")
    end = -1
    for m in re.finditer(r"[.!?](\s|$)", t):
        if m.end() - 1 <= limit:
            end = m.end()
    out = t[:end].strip() if end > 40 else None
    if out is None:
        cut = t[:limit]
        sp = cut.rfind(" ")
        cut = cut[:sp] if sp > 40 else cut
        words = cut.split()
        while words and words[-1].lower().strip(",.") in DANGLING:
            words.pop()
        out = " ".join(words).strip(" ,;") + "\u2026"
    out = re.sub(r"\s+\d{1,2}[.)]*\s*$", "", out)        # trailing list numbering
    out = re.sub(r"\s*[•\-*]\s*$", "", out)
    return out.strip()


ap = argparse.ArgumentParser()
ap.add_argument("--apply", action="store_true")
ap.add_argument("--refresh", action="store_true")
a = ap.parse_args()
if os.path.exists(CACHE) and not a.refresh:
    rows = json.load(io.open(CACHE, encoding="utf-8"))
    print("products from cache", len(rows))
else:
    rows, after, has = [], None, True
    while has:
        d = gql(Q, {"after": after})["products"]
        rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
    io.open(CACHE, "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False))
    print("products fetched", len(rows))

ART = re.compile(r"^(about this item|product highlights|highlights|features|description|specifications|"
                 r"product description|key features|details|\d{1,2}[.)]\s|[•\-*]\s)", re.I)

SPEC = re.compile(r"^(brand|material|materials|color|colour|size|dimensions|weight|style|shape|package|shipping|"
                  r"assembly|number of|item)\b", re.I)

need = []
for r in rows:
    d = ((r.get("seo") or {}).get("description") or "").strip()
    if d and PLACEHOLDER not in d.lower() and 70 <= len(d) <= 175 and not ART.match(d):
        continue
    prose = plain(r.get("descriptionHtml"))
    if len(prose) < 60 or SPEC.match(prose):
        continue
    cand = body_of(prose) + " " + TAIL
    need.append({"id": r["id"], "handle": r["handle"], "old": d, "new": cand, "kind": "placeholder" if d else "missing",
                 "t": ((r.get("seo") or {}).get("title") or "").strip()})

seen = collections.defaultdict(list)
for p in need:
    seen[p["new"].lower()].append(p)
COLW = set("white black gray grey brown beige blue navy green red pink purple gold silver oak walnut wood metal"
           " cream ivory tan teal sage charcoal natural clear".split())


def attr_of(handle, title):
    for v in [x.lower() for x in re.split(r"[-_ ]+", handle)]:
        if v in COLW:
            return v.title()
    m = re.search(r"(\d{1,2})-(\d{1,2})-ft", handle)
    if m:
        return "%sx%s ft" % m.groups()
    m = re.search(r"-(\d{2,4})-inch", handle)
    if m:
        return "%s in" % m.group(1)
    for v in [x.lower() for x in re.split(r"[-_ ]+", handle)][-3:]:
        if v in COLW:
            return v.title()
    return ""


plan = []
for k, grp in seen.items():
    if len(grp) == 1:
        plan.append(grp[0]); continue
    toks = {}
    for p in grp:
        clean = []
        for t in re.split(r"[-_ ]+", p["handle"].lower()):
            t = re.sub(r"(b|w|p|s)[0-9a-z]{4,}$", "", t)      # supplier code stuck to the word
            t = re.sub(r"[0-9]{4,}$", "", t)
            t = t.strip()
            if t:
                clean.append(t)
        toks[p["id"]] = set(clean)
    common = set.intersection(*toks.values()) if toks else set()
    STOP = {"and", "with", "for", "the", "a", "of", "to", "in", "on", "version", "and", "set", "pcs", "ft",
        "inch", "new", "only", "style", "item", "product", "piece", "pack", "plus"}
    for p in grp:            # identical summaries: name the token that actually separates the siblings
        extra = sorted(toks[p["id"]] - common, key=lambda t: (-len(t), t))
        extra = [t for t in extra if t in COLW][:1]
        q = dict(p)
        if extra:
            label = " ".join(x.title() if len(x) < 4 else x.capitalize() for x in reversed(extra))
            body = p["new"].rsplit(" " + TAIL, 1)[0]
            if len(body + " (" + label + "). " + TAIL) <= 165:
                q["new"] = body + " (" + label + "). " + TAIL
            else:
                q["new"] = body[:max(60, 165 - len(TAIL) - len(label) - 5)].rstrip(" ,") + "\u2026 (" + label + "). " + TAIL
        plan.append(q)
print("plan", len(plan), "| missing", sum(1 for p in plan if p["kind"] == "missing"),
      "| placeholder", sum(1 for p in plan if p["kind"] == "placeholder"))
for p in plan[:5]:
    print("  ", p["handle"][:36], "->", p["new"])
io.open("dist/product_seo_desc_plan.json", "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))

if not a.apply:
    print("dry run"); sys.exit(0)
from concurrent.futures import ThreadPoolExecutor


def one(p):
    try:
        t = (p.get("t") or "").strip()
        w = (gql(UPD, {"id": p["id"], "d": p["new"], "t": t}) if t else gql(UPD_D, {"id": p["id"], "d": p["new"]}))["productUpdate"]
        if w["userErrors"]:
            return p["handle"], "ERR %s" % w["userErrors"]
        if (w["product"]["seo"]["description"] or "") != p["new"]:
            return p["handle"], "NULLED"
        return p["handle"], None
    except Exception as e:
        return p["handle"], "EXC " + str(e)[:60]


ok = err = 0
with ThreadPoolExecutor(max_workers=8) as ex:
    for i, (h, e) in enumerate(ex.map(one, plan), 1):
        if e:
            err += 1; print("  ", h[:40], e)
        else:
            ok += 1
        if i % 300 == 0:
            print("  ...", i, "ok", ok, "err", err)
print("updated", ok, "errors", err)
