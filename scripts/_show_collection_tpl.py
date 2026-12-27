# -*- coding: utf-8 -*-
import io, json
p = r"theme_snapshot\pdp\templates__collection.json"
raw = io.open(p, encoding="utf-8-sig").read()
d = json.loads(raw)
for sk, sv in d["sections"].items():
    print(sk, "|", sv.get("type"))
print("ORDER:", d["order"][:8])
