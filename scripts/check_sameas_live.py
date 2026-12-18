import json, re, urllib.request

proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def get(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    with op.open(r, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


h = get("https://reewii.com/pages/open-data")
blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h, re.S)
found = None
for b in blocks:
    try:
        d = json.loads(b)
    except Exception:
        continue
    for node in (d if isinstance(d, list) else [d]):
        if isinstance(node, dict) and node.get("@type") == "Organization":
            found = node
        if isinstance(node, dict) and "@graph" in node:
            for n in node["@graph"]:
                if isinstance(n, dict) and n.get("@type") == "Organization":
                    found = node and n
print("org node found:", bool(found))
if found:
    same = found.get("sameAs") or []
    print("sameAs count:", len(same))
    for s in same:
        print("  ", s)
    print("netlify present:", any("netlify" in s for s in same))
print("raw netlify mentions in html:", h.count("netlify.app"))
