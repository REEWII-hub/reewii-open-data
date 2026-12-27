# -*- coding: utf-8 -*-
"""Audit which of the 6 GEO items are actually live: answer blocks, Organization sameAs,
llms.txt cite-as, Dataset dateModified, homepage ItemList."""
import io, json, re, time, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


def get(url, tries=2):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        except Exception as e:
            print("  ! fetch fail", url, e)
            time.sleep(2)
    return ""


def lds(html):
    out = []
    for m in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            d = json.loads(m.strip())
        except Exception:
            continue
        if isinstance(d, list):
            out.extend(d)
        elif isinstance(d, dict):
            if "@graph" in d:
                out.extend(d["@graph"])
            else:
                out.append(d)
    return out


def types(d):
    t = d.get("@type")
    return t if isinstance(t, list) else [t]


print("=" * 78)
print("1) 首页 schema 与 ItemList")
home = get("https://reewii.com/?cb=%d" % time.time())
print("   HTML chars:", len(home))
h = lds(home)
print("   ld blocks:", len(h), "| types:", sorted({str(t) for d in h for t in types(d)}))
for d in h:
    if "Organization" in types(d) or "WebSite" in types(d):
        print("   %s sameAs: %s" % (types(d), json.dumps(d.get("sameAs"), ensure_ascii=False)))
        print("   %s keys: %s" % (types(d), list(d.keys())))
print("   ItemList present:", any("ItemList" in types(d) for d in h))

print("=" * 78)
print("2) llms.txt")
ll = get("https://reewii.com/llms.txt")
print("   chars:", len(ll))
for kw in ["10.5281", "DOI", "Cite as", "cite", "zenodo", "github"]:
    n = len(re.findall(kw, ll, re.I))
    print("   %-9s hits: %d" % (kw, n))
m = re.search(r"(?i)(cite as[^\n]{0,200})", ll)
print("   cite-as line:", m.group(1) if m else "NONE")
m = re.search(r"(?i)(.{0,80}10\.5281[^\s]*.{0,120})", ll)
print("   doi context:", re.sub(r"\s+", " ", m.group(1)) if m else "NONE")

print("=" * 78)
print("3) 开放数据页 answer block / Dataset dateModified")
pages = ["/pages/open-data", "/pages/closet-depth-sizes"]
for p in pages:
    html = get("https://reewii.com" + p)
    blocks = lds(html)
    ds = [d for d in blocks if "Dataset" in types(d)]
    print("  %-28s chars %8d | shortversion: %s | rw-aba: %s | ld types %s" % (
        p, len(html), "The short version" in html, "rw-aba" in html,
        sorted({str(t) for d in blocks for t in types(d)})[:12]))
    for d in ds[:2]:
        print("      Dataset dateModified=%s version=%s" % (d.get("dateModified"), d.get("version")))
