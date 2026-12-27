# -*- coding: utf-8 -*-
"""Verify one collection per template suffix actually renders exactly one H1.

Pages through collections to find a representative handle for every templateSuffix,
then checks each via Firecrawl markdown (counts lines starting with '# ').

  python scripts\verify_h1_by_suffix.py            # report only
"""
import io, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, gql

FC_KEY = ENV["FIRECRAWL_API_KEY"]
PROXY = "http://127.0.0.1:7890"
Q = """query($after: String) { collections(first: 250, after: $after) { nodes { handle templateSuffix } pageInfo { hasNextPage endCursor } } }"""

reps, after, total = {}, None, 0
while True:
    d = gql(Q, {"after": after})["collections"]
    for n in d["nodes"]:
        total += 1
        s = n["templateSuffix"] or "(default)"
        reps.setdefault(s, n["handle"])
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]
print("collections:", total, "| suffixes:", len(reps))

op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))


def h1(url):
    payload = json.dumps({"url": url, "formats": ["markdown"], "onlyMainContent": False}).encode()
    for attempt in range(3):
        try:
            r = json.loads(op.open(urllib.request.Request("https://api.firecrawl.dev/v2/scrape", data=payload,
                                                          headers={"Authorization": "Bearer " + FC_KEY,
                                                                   "Content-Type": "application/json"}), 
                                   timeout=120).read())
            md = r["data"]["markdown"]
            h1s = [l[2:].strip()[:70] for l in md.split("\n") if l.startswith("# ")]
            return h1s
        except Exception as e:
            err = str(e)[:120]
            time.sleep(3 + 3 * attempt)
    return ["ERR:" + err]

out = []
for s, h in sorted(reps.items()):
    hs = h1("https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()) % 9973))
    ok = "OK" if len(hs) == 1 else "BAD"
    print("%-4s %-22s %-28s %s" % (ok, s[:22], h[:28], hs), flush=True)
    out.append({"suffix": s, "handle": h, "h1": hs})
io.open(os.path.join("dist", "coll_h1_by_suffix.json"), "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))
bad = [o for o in out if len(o["h1"]) != 1]
print("BAD count:", len(bad), "of", len(out))
