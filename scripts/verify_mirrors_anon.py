# -*- coding: utf-8 -*-
"""Anonymous read of the public Kaggle dataset page and the Zenodo v2.2.0 record."""
import json, re, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}

def get(u):
    return op.open(urllib.request.Request(u, headers=H), timeout=90).read().decode("utf-8", "replace")

page = get("https://www.kaggle.com/datasets/reewiishop/reewii-open-data")
print("kaggle page chars      :", len(page))
print("kaggle has doi string  :", "10.5281/zenodo.25243603" in page)
print("kaggle has 'Cite as'   :", "Cite as" in page)
print("kaggle has v2.3.0      :", "v2.3.0" in page)
m = re.search(r'"(?:versionNumber|currentVersionNumber)"\s*:\s*(\d+)', page)
print("kaggle version number  :", m.group(1) if m else "n/a")

rec = json.loads(get("https://zenodo.org/api/records/25290889"))
md = rec.get("metadata", {})
desc = re.sub(r"<[^>]+>", " ", md.get("description", ""))
print("\nzenodo title           :", md.get("title"))
print("zenodo version field   :", md.get("version"))
print("zenodo has concept doi :", "25243603" in desc)
print("zenodo mentions 25243604:", "25243604" in desc)
print("zenodo mentions figshare:", "figshare" in desc.lower())
print("zenodo mentions supersede:", "supersede" in desc.lower())
