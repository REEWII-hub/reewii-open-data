import re
import sys

import requests

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130"})
S.proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}

url = sys.argv[1]
domain = sys.argv[2] if len(sys.argv) > 2 else "reewii.com"

r = S.get(url, timeout=45)
print(r.status_code, len(r.content))
html = r.text

tags = re.findall(r"<a\b[^>]*>", html, flags=re.I)
seen = {}
for t in tags:
    m = re.search(r'href\s*=\s*["\']([^"\']+)["\']', t, flags=re.I)
    if not m:
        continue
    href = m.group(1)
    if domain not in href:
        continue
    rel = re.search(r'rel\s*=\s*["\']([^"\']*)["\']', t, flags=re.I)
    relv = (rel.group(1) if rel else "").strip().lower()
    key = (href, relv or "dofollow")
    seen[key] = seen.get(key, 0) + 1

dofollow = sum(1 for (h, rel) in seen if rel == "dofollow")
print("unique target+rel:", len(seen), "dofollow:", dofollow)
for href, rel in list(seen)[:30]:
    print("  ", rel, href)
