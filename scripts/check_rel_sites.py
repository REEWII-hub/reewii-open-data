# -*- coding: utf-8 -*-
import re, urllib.request

proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

TARGETS = [
    ("GitHub Pages mirror (recheck)", "https://reewii-hub.github.io/reewii-open-data/"),
    ("HF Space page", "https://huggingface.co/spaces/reewii/reewii-open-data-explorer"),
    ("HF dataset page", "https://huggingface.co/datasets/reewii/reewii-open-data"),
    ("Kaggle dataset", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data"),
    ("PyPI project", "https://pypi.org/project/reewii-open-data/"),
    ("GitHub repo", "https://github.com/REEWII-hub/reewii-open-data"),
    ("Telegraph page 1", "https://telegra.ph/US-Furniture-Clearance-Cheat-Sheet-The-Numbers-Behind-a-Room-That-Works-12-17"),
]

for name, url in TARGETS:
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with op.open(r, timeout=90) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"{name}: ERR {type(e).__name__} {e}"[:120])
        continue
    anchors = re.findall(r"<a\b[^>]*>", html)
    df = [a for a in anchors if "reewii.com" in a and "nofollow" not in a.lower()]
    nf = [a for a in anchors if "reewii.com" in a and "nofollow" in a.lower()]
    print(f"== {name}: {len(html)} bytes, anchors={len(anchors)}, reewii dofollow={len(df)}, nofollow={len(nf)}")
    if df:
        print("   df sample:", df[0][:150])
