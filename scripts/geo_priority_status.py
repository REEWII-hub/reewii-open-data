# -*- coding: utf-8 -*-
"""Completion audit for the six GEO priorities: which ones actually shipped and are live."""
import io, json, re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
op = urllib.request.build_opener()


def get(u):
    return op.open(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")


# 1. answer blocks on collection pages
listing = get("https://reewii.com/collections")
handles = []
for h in re.findall(r'href="/collections/([a-z0-9\-]+)"', listing):
    if h not in handles:
        handles.append(h)
print("collections on /collections:", len(handles))
probe = handles[:24]
have = 0
rows = []
for hdl in probe:
    try:
        h = get("https://reewii.com/collections/%s?cb=1" % hdl)
    except Exception as e:
        rows.append((hdl, "ERR", 0))
        continue
    marker = ("rw-answer" in h) or ("answer-block" in h)
    m = re.search(r'<div[^>]*class="[^"]*rw-answer[^"]*"[^>]*>(.*?)</div>', h, re.S)
    words = len(re.sub(r"<[^>]+>", " ", m.group(1)).split()) if m else 0
    have += 1 if marker else 0
    rows.append((hdl, "yes" if marker else "no", words))
print("answer block present: %d/%d" % (have, len(probe)))
for hdl, s, w in rows:
    print("   %-38s %-4s %s" % (hdl, s, ("%d words" % w) if w else ""))

# 2. cite page
c = get("https://reewii.com/pages/cite-reewii-open-data")
print("\ncite page chars:", len(c), "| BibTeX:", "BibTeX" in c, "| DOI:", "10.5281/zenodo.25243603" in c)

# 3. llms.txt
l = get("https://reewii.com/llms.txt")
print("llms.txt chars:", len(l), "| cite as:", "Cite as" in l or "cite as" in l, "| v2.3.0:", "v2.3.0" in l)

# 4. changelog page dateModified
ch = get("https://reewii.com/pages/open-data-changelog")
dm = re.findall(r'"dateModified"\s*:\s*"([^"]+)"', ch)
print("changelog dateModified:", dm[:3], "| v2.3.0 present:", "2.3.0" in ch)
