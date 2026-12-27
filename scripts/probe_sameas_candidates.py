# -*- coding: utf-8 -*-
import re, json, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}


def get(url, timeout=45):
    r = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.geturl(), resp.read(400000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:
        return None, url, type(e).__name__


st, _, html = get("https://reewii.com/?cb=brand2")
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
    if '"Organization"' in blk:
        d = json.loads(blk)
        print("ORG @id:", d.get("@id"), "| url:", d.get("url"))
        print("sameAs (%d):" % len(d.get("sameAs", [])))
        for u in d.get("sameAs", []):
            print("   ", u)
        print("contactPoint:", json.dumps(d.get("contactPoint"), ensure_ascii=False)[:300])
        break

CAND = [
    "https://www.linkedin.com/company/reewii",
    "https://dev.to/reewii",
    "https://reewii.substack.com",
    "https://reewii.neocities.org",
    "https://www.reddit.com/user/reewii",
    "https://figshare.com/articles/dataset/35336998",
    "https://data.mendeley.com/datasets/69wsz4p8n9/1",
    "https://huggingface.co/reewii",
    "https://www.kaggle.com/reewiishop",
    "https://pinterest.com/reewii",
    "https://www.instagram.com/reewii",
    "https://x.com/reewii",
    "https://www.trustpilot.com/review/reewii.com",
    "https://reewii.com/pages/about",
]
print("\n== candidate probes")
for u in CAND:
    code, final, body = get(u)
    title = ""
    m = re.search(r"<title[^>]*>(.*?)</title>", body or "", re.S | re.I)
    if m:
        title = re.sub(r"\s+", " ", m.group(1)).strip()[:80]
    print("%-62s %-5s %-46s %s" % (u, code, title, "-> " + final if final != u else ""))
