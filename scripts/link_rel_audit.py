# -*- coding: utf-8 -*-
"""Audit which of our existing external properties actually carry a followable
link to reewii.com. Fetches each page and reports the rel attribute of every
anchor pointing at reewii.com.

  python link_rel_audit.py
out: dist/link-rel-audit.json
"""
import io, json, os, re, subprocess, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "link-rel-audit.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

PAGES = [
    ("dev.to #1", "https://dev.to/reewii_open_data/24-open-csvs-for-us-furniture-sizes-and-clearances-196m"),
    ("dev.to #2", "https://dev.to/reewii_open_data/where-us-furniture-dimensions-actually-come-from-six-source-tiers-5df"),
    ("dev.to #3", "https://dev.to/reewii_open_data/the-four-measurements-that-decide-whether-furniture-actually-fits-24mo"),
    ("dev.to #4", "https://dev.to/reewii_open_data/your-sofa-fits-the-room-the-door-is-a-different-calculation-4k6m"),
    ("dev.to profile", "https://dev.to/reewii_open_data"),
    ("hashnode", "https://reewii.hashnode.dev/"),
    ("substack", "https://reewii.substack.com/"),
    ("zenodo record", "https://zenodo.org/records/25243603"),
    ("kaggle dataset", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data"),
    ("huggingface", "https://huggingface.co/datasets/reewii/reewii-open-data"),
    ("github repo", "https://github.com/REEWII-hub/reewii-open-data"),
    ("github release", "https://github.com/REEWII-hub/reewii-open-data/releases"),
    ("netlify mirror", "https://reewii-open-data-explorer.netlify.app/"),
    ("cf pages mirror", "https://reewii-open-data.pages.dev/"),
    ("vercel mirror", "https://reewii-open-data.vercel.app/"),
    ("render mirror", "https://reewii-open-data.onrender.com/"),
    ("hf space", "https://reewii-reewii-open-data.hf.space/"),
    ("gh pages", "https://reewii-hub.github.io/reewii-open-data/"),
]

A = re.compile(r"<a\b[^>]*>", re.I)
HREF = re.compile(r'href\s*=\s*["\']([^"\']+)["\']', re.I)
REL = re.compile(r'rel\s*=\s*["\']([^"\']*)["\']', re.I)


def fetch(url):
    r = subprocess.run(["curl.exe", "-sL", "-m", "45", "-A", UA,
                        "-x", "http://127.0.0.1:7890", "-w", "\n__CODE__%{http_code}", url],
                       capture_output=True)
    body = r.stdout.decode("utf-8", "ignore")
    code = "0"
    m = re.search(r"__CODE__(\d+)$", body)
    if m:
        code = m.group(1)
        body = body[:m.start()]
    return code, body


rows = []
for name, url in PAGES:
    code, html = fetch(url)
    anchors = []
    for tag in A.findall(html):
        h = HREF.search(tag)
        if not h:
            continue
        href = h.group(1)
        if "reewii.com" not in href and not href.startswith("/pages/"):
            continue
        rel = REL.search(tag)
        anchors.append({"href": href[:120],
                        "rel": (rel.group(1).lower() if rel else "")})
    follow = [a for a in anchors if not re.search(r"nofollow|ugc|sponsored", a["rel"])]
    rows.append({"page": name, "url": url, "status": code, "html_bytes": len(html),
                 "reewii_links": len(anchors), "follow": len(follow),
                 "sample": (follow or anchors)[:3]})
    print("%-18s %s  links=%-3d follow=%-3d  %s" % (
        name, code, len(anchors), len(follow),
        ", ".join("%s[%s]" % (a["href"][-38:], a["rel"] or "dofollow") for a in (follow or anchors)[:2])))
    time.sleep(1)

json.dump(rows, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nfollower domains:", sum(1 for r in rows if r["follow"] > 0), "/", len(rows))
