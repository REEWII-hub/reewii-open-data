# -*- coding: utf-8 -*-
"""审计 AI 引荐落地最多的 PDP：渲染正文、规格事实、JSON-LD 字段、FAQ。"""
import io, json, re, urllib.request, csv, time

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}
SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-ga4-ai-landing-pages-2026-12-20.csv"
raw = list(csv.DictReader(io.open(SRC, encoding="utf-8-sig")))
rows = [r for r in raw if r["type"] in ("product", "pdp_in_collection")][:20]
print("auditing %d PDPs" % len(rows))


def fetch(u):
    r = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(r, timeout=90) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")


def txt_of(html):
    h = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    h = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", t)


res = []
for r in rows:
    lp = r["landing_page"]
    # /collections/x/products/handle -> /products/handle
    path = re.sub(r"^/collections/[^/]+/products/", "/products/", lp).split("?")[0]
    u = "https://reewii.com%s?cb=aipdp" % path
    try:
        st, html = fetch(u)
    except Exception as e:
        print("%-70s ERR %s" % (path[:70], type(e).__name__))
        continue
    t = txt_of(html)
    words = len(t.split())
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    types = []
    prod = None
    faq = False
    for blk in lds:
        try:
            d = json.loads(blk)
        except Exception:
            types.append("PARSE_ERR")
            continue
        for o in (d if isinstance(d, list) else [d]):
            # 可能嵌 @graph
            objs = o.get("@graph", [o]) if isinstance(o, dict) else [o]
            for ob in objs:
                if not isinstance(ob, dict):
                    continue
                ty = ob.get("@type")
                types.append(ty if isinstance(ty, str) else str(ty))
                if ty == "Product":
                    prod = ob
                if ty == "FAQPage":
                    faq = True
    fields = []
    if prod:
        for k in ("sku", "brand", "material", "weight", "depth", "width", "height", "additionalProperty",
                  "aggregateRating", "review", "gtin", "mpn", "color", "size"):
            if prod.get(k):
                fields.append(k)
        offers = prod.get("offers") or {}
        if isinstance(offers, list):
            offers = offers[0] if offers else {}
        for k in ("price", "availability", "priceCurrency"):
            if offers.get(k):
                fields.append("offers." + k)
    has_spec_table = bool(re.search(r"(Dimensions|Product Dimensions|Item Dimensions|Specifications)", t, re.I))
    in_facts = len(re.findall(r"\b\d+(\.\d+)?\s?(in|inch|inches|\")\b", t, re.I))
    res.append({"path": path, "sess": int(r["sessions"]), "words": words, "in_facts": in_facts,
                "ld": ",".join(sorted(set(types))), "prod_fields": ",".join(fields),
                "faq": "Y" if faq else "-", "spec": "Y" if has_spec_table else "-"})
    print("%-58s s=%-3s w=%-4d in=%-3d faq=%s spec=%s | %s" % (
        path[:58], r["sessions"], words, in_facts, "Y" if faq else "-", "Y" if has_spec_table else "-",
        ",".join(sorted(set(types)))[:60]))
    print("      fields: %s" % ",".join(fields))
    time.sleep(0.4)

avg = sum(x["words"] for x in res) / max(1, len(res))
print("\navg words=%.0f  pages=%d  faq=%d  spec_table=%d  product_ld=%d" % (
    avg, len(res), sum(1 for x in res if x["faq"] == "Y"), sum(1 for x in res if x["spec"] == "Y"),
    sum(1 for x in res if "Product" in x["ld"])))
print("no-dimension-fields:", sum(1 for x in res if "depth" not in x["prod_fields"] and "width" not in x["prod_fields"]))
