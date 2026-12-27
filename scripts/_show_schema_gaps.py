# -*- utf-8 -*-
import io, json

rows = json.load(io.open("dist/pages_schema_matrix.json", encoding="utf-8"))
ok = [r for r in rows if r.get("status") == 200]
print("总", len(rows), "非200:", [(r["url"], r.get("status"), r.get("error")) for r in rows if r.get("status") != 200])
print("\nH1!=1:", [(r["url"].replace("https://reewii.com", ""), r["h1"]) for r in ok if r.get("h1") != 1])
print("\ndesc缺失:", [r["url"].replace("https://reewii.com", "") for r in ok if not r.get("desc")])
print("\ntitle>65:")
for r in ok:
    if r["title_len"] > 65:
        print("  %-42s %d  %s" % (r["url"].replace("https://reewii.com", ""), r["title_len"], r["title"]))
miss = [r["url"].replace("https://reewii.com", "") for r in ok if not r["WebPage"]]
print("\n无 WebPage:", len(miss))
print("\n".join(miss))
