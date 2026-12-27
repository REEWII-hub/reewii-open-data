# -*- utf-8 -*-
"""Measure FAQ uniqueness across collections: same questions/answers repeated?"""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 60, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title metafield(namespace: "custom", key: "faq_json") { value } } } }"""
rows, after, has = [], None, True
while has and len(rows) < 60:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]
    has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

sig_a, sig_q, n = {}, {}, 0
for c in rows:
    v = (c.get("metafield") or {}).get("value")
    if not v:
        print("%-28s NO FAQ" % c["handle"]); continue
    n += 1
    try:
        faqs = json.loads(v)
    except Exception:
        print("%-28s JSON FAIL" % c["handle"]); continue
    qs = [(f.get("q") or f.get("question") or "") for f in faqs]
    ans = [(f.get("a") or f.get("answer") or "") for f in faqs]
    qh = hashlib.md5("|".join(qs).encode()).hexdigest()[:8]
    ah = hashlib.md5("|".join(ans).encode()).hexdigest()[:8]
    sig_q.setdefault(qh, []).append(c["handle"])
    sig_a.setdefault(ah, []).append(c["handle"])
    print("%-28s n=%d qsig=%s asig=%s" % (c["handle"], len(faqs), qh, ah))

print("\ncollections with FAQ:", n)
print("distinct question sets:", len(sig_q), "| largest group:", max(len(v) for v in sig_q.values()))
print("distinct answer sets:  ", len(sig_a), "| largest group:", max(len(v) for v in sig_a.values()))
dup = [v for v in sig_a.values() if len(v) > 1]
print("shared answer sets:", len(dup), "covering", sum(len(v) for v in dup), "collections")
