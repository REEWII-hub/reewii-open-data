# -*- coding: utf-8 -*-
"""Fetch live /llms.txt and the cite page, print the DOI-related excerpts."""
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")


t = get("https://reewii.com/llms.txt?t=%d" % time.time())
print("llms.txt chars", len(t))
i = t.find("Permanent identifiers")
print("---- llms.txt around Permanent identifiers ----")
print(t[max(0, i - 700):i + 1400] if i > 0 else "NOT FOUND")
print()
print("---- llms.txt occurrences of 10.5281 ----")
for m in re.finditer(r"10\.5281[^\s,;)\]]*", t):
    print("  ", m.group(0), "| ctx:", re.sub(r"\s+", " ", t[max(0, m.start() - 90):m.start()])[-90:])
