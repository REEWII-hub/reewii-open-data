# -*- utf-8 -*-
"""Verify exactly one H1 on one representative page per collection template suffix (Firecrawl html)."""
import json, os, re, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

KEY = [l.split("=", 1)[1].strip() for l in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines() if l.startswith("FIRECRAWL_API_KEY=")][0]
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle templateSuffix } } }"""

def scrape(url):
    body = json.dumps({"url": url, "formats": ["html"], "onlyMainContent": False}).encode()
    req = urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=body, method="POST",
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for _ in range(3):
        try:
            d = json.loads(op.open(req, timeout=180).read().decode())
            if d.get("success"):
                return d["data"].get("html") or ""
        except Exception as e:
            print("  retry", str(e)[:50]); time.sleep(12)
    return ""

rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

suf = {}
for c in rows:
    suf.setdefault(c["templateSuffix"] or "(blank)", []).append(c["handle"])
print("collections", len(rows), "suffixes", len(suf))

report = []
for s, hs in sorted(suf.items(), key=lambda kv: kv[0]):
    h = sorted(hs)[0]
    html = scrape("https://reewii.com/collections/%s?hsuf=1" % h)
    m = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    txt = [re.sub(r"<[^>]+>", " ", x).strip()[:50] for x in m]
    report.append({"suffix": s, "handle": h, "n_suffix_members": len(hs), "h1": len(m), "texts": txt, "chars": len(html)})
    print("%-24s %-34s members %4d | h1 %d %s" % (s, h, len(hs), len(m), txt), flush=True)
    time.sleep(3)

json.dump(report, open("dist/coll_h1_full.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
bad = [r for r in report if r["h1"] != 1]
print("FAIL suffixes:", [(r["suffix"], r["handle"], r["h1"]) for r in bad])
