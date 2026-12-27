# -*- coding: utf-8 -*-
"""List collections whose H1 count != 1 from the latest audit JSON."""
import io, json

records = json.loads(io.open(r"dist\collections_audit.json", encoding="utf-8-sig").read())
bad = [r for r in records if r.get("h1") not in (1, None)]
print("total records:", len(records), "bad:", len(bad))
for r in bad:
    print("%-45s h1=%s status=%s" % (r.get("url"), r.get("h1"), r.get("status")))
