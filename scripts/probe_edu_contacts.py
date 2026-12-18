import re
import sys

import requests

S = requests.Session()
S.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"
    }
)
S.proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}

urls = sys.argv[1:]
for u in urls:
    try:
        r = S.get(u, timeout=30)
        mails = sorted(set(re.findall(r"mailto:([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", r.text)))
        print(f"{r.status_code} {u} bytes={len(r.text)}")
        for m in mails[:8]:
            print("   mail:", m)
    except Exception as e:
        print("ERR", u, str(e)[:120])
