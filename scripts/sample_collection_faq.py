# -*- utf-8 -*-
"""抽样 24 个集合页：FAQ 实体条数 + 问题文案是否跨集合重复（判断是通用模板还是按类目定制）。"""
import io, json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor

AUD = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_schema_audit.json"
res = [r for r in json.load(io.open(AUD, encoding="utf-8")) if "error" not in r]
ok = [r for r in res if r.get("products")]
step = max(1, len(ok) // 24)
sample = ok[::step][:24]
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Cache-Control": "no-cache"}


def one(r):
    h = r["handle"]
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/collections/%s?cb=smp" % h, headers=UA),
                       timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        return h, None, [], str(e)[:40]
    n, qs = 0, []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            o = json.loads(m.group(1).strip())
        except Exception:
            continue
        if o.get("@type") in ("FAQPage", ["FAQPage"]):
            me = o.get("mainEntity") or []
            n = len(me)
            qs = [(x.get("name") or "")[:60] for x in me]
    return h, n, qs, None


with ThreadPoolExecutor(max_workers=4) as ex:
    out = list(ex.map(one, sample))

print("%-38s %-6s %s" % ("handle", "faq#", "first question"))
sigs = {}
for h, n, qs, err in out:
    print("%-38s %-6s %s %s" % (h, n if n is not None else "ERR", (qs[0] if qs else err or ""), ""))
    sig = tuple(qs)
    sigs.setdefault(sig, []).append(h)
print("\n不同问法组合数:", len(sigs))
for sig, hs in list(sigs.items())[:3]:
    print("  组合被 %d 个集合共用，样例: %s" % (len(hs), hs[:3]))
    for q in sig[:5]:
        print("     -", q)
