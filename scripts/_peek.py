import json, io
d = json.load(io.open("datasets.json", encoding="utf-8"))
items = d if isinstance(d, list) else d.get("datasets", [])
print("count:", len(items))
for it in items[:4]:
    print({k: it.get(k) for k in ("key", "name", "homepage", "page_url", "url")})
print("keys available:", list(items[0].keys()))
