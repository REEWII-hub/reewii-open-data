# -*- coding: utf-8 -*-
"""扫外站副本里的旧口径：24 datasets / 275 rows / v2.2.0 / Harvard Dataverse。

Gemini 在实测里仍然答「24 datasets, 275 rows, v2.2.0」并列出 Harvard Dataverse，
说明它读到的是外站旧副本，不是主站。这个脚本把外站副本逐个抓下来对齐。
"""
import json
import re
import urllib.request

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

URLS = [
    ("hashnode-blog", "https://reewii.hashnode.dev/"),
    ("hashnode-post-dataset", "https://reewii.hashnode.dev/reewii-open-data-free-us-furniture-dimension-datasets"),
    ("devto-profile", "https://dev.to/reewii"),
    ("substack", "https://reewiiin.substack.com/"),
    ("hf-dataset-card", "https://huggingface.co/datasets/reewii/reewii-open-data"),
    ("hf-raw-readme", "https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md"),
    ("zenodo-concept", "https://zenodo.org/records/25243603"),
    ("kaggle-dataset", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data"),
    ("mendeley", "https://data.mendeley.com/datasets/69wsz4p8n9/1"),
    ("figshare", "https://figshare.com/articles/dataset/35336998"),
    ("readthedocs", "https://reewii-data-reference.readthedocs.io/"),
    ("gitbook", "https://reewii.gitbook.io/reewii-docs"),
    ("pypi", "https://pypi.org/project/reewii-open-data/"),
    ("github-readme", "https://raw.githubusercontent.com/REEWII-hub/reewii-open-data/main/README.md"),
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/"),
]

PAT = {
    "old_24_datasets": re.compile(r"24\s+(?:datasets|tables)", re.I),
    "old_275_rows": re.compile(r"275\s+rows", re.I),
    "old_v220": re.compile(r"v2\.2\.0", re.I),
    "old_v230": re.compile(r"v2\.3\.0", re.I),
    "dataverse": re.compile(r"dataverse|10\.7910", re.I),
    "new_25": re.compile(r"25\s+(?:datasets|tables)", re.I),
    "new_287": re.compile(r"287\s+rows", re.I),
    "new_v240": re.compile(r"v2\.4\.0", re.I),
}

rows = []
for name, url in URLS:
    try:
        r = CLEAN.open(urllib.request.Request(url, headers=UA), timeout=45)
        body = r.read().decode("utf-8", "replace")
        status = r.status
    except urllib.error.HTTPError as e:
        body, status = "", e.code
    except Exception as e:
        body, status = "ERR " + str(e)[:60], None
    flat = re.sub(r"<[^>]+>", " ", body)
    flat = re.sub(r"\s+", " ", flat)
    hits = {k: len(p.findall(flat)) for k, p in PAT.items()}
    rows.append({"name": name, "url": url, "status": status, "len": len(body), **hits})
    print("%-22s %-5s len=%-7d 24t=%-3d 275r=%-3d v220=%-3d v230=%-3d DV=%-3d | 25t=%-3d 287r=%-3d v240=%-3d" % (
        name, status, len(body), hits["old_24_datasets"], hits["old_275_rows"], hits["old_v220"],
        hits["old_v230"], hits["dataverse"], hits["new_25"], hits["new_287"], hits["new_v240"]))

with open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\offsite_version_scan.json",
          "w", encoding="utf-8") as fh:
    json.dump(rows, fh, ensure_ascii=False, indent=2)
print("\n-> dist/offsite_version_scan.json")
