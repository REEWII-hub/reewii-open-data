# -*- utf-8 -*-
"""Compare the subject named in the meta description template against the collection title."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title seo { description } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

PATTERNS = [r"Shop the (.{2,40}?) collect", r"Discover ReeWii[’']?s? (.{2,40}?)(?:\s+(?:a|the|collection|designed|featuring|where)|,|\.|$)",
            r"Browse ReeWii (.{2,40}?)(?:\s+for|\s+at|,|\.|$)", r"Explore the (.{2,40}?)(?:\s+at ReeWii|,|\.|$)"]
STOP = {"the", "a", "an", "and", "or", "of", "for", "with", "in", "on", "your", "reewii", "premium", "modern", "our", "all"}
def toks(s):
    return {w for w in re.findall(r"[a-z]+", (s or "").lower()) if w not in STOP and len(w) > 2}

flag = []
for c in rows:
    d = ((c.get("seo") or {}).get("description") or "")
    subj = ""
    for p in PATTERNS:
        m = re.search(p, d, re.I)
        if m:
            subj = m.group(1); break
    if not subj:
        continue
    st, tt = toks(subj), toks(c["title"])
    if not tt or not st:
        continue
    if not (st & tt):
        flag.append({"handle": c["handle"], "title": c["title"], "subject": subj, "desc": d[:140]})
print("subject mismatch:", len(flag))
for f in flag[:25]:
    print("- %-30s title=%-28s subject=%s" % (f["handle"][:30], f["title"][:28], f["subject"][:40]))
