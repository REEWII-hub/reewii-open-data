# -*- utf-8 -*-
import json, re
d = json.load(open("dist/figshare_35336998_before.json", encoding="utf-8"))
desc = d["description"]
print("LEN", len(desc))
print("---FULL---")
print(desc)
print("---HITS---")
for pat in ["v2.2.0", "24 tables", "275 rows", "24-table", "25290889", "10.7910"]:
    for m in re.finditer(re.escape(pat), desc):
        s = max(0, m.start() - 60)
        print(pat, "=>", desc[s:m.start() + 60].replace("\n", " "))
