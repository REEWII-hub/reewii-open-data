# -*- utf-8 -*-
"""Set the living-room banner title tag to h2 so the hero provides the only H1."""
import io, json

P = "theme_snapshot/pdp/templates__collection.living-room.json"
raw = io.open(P, encoding="utf-8").read()
head = raw[:raw.index("*/") + 2] if raw.lstrip().startswith("/*") else ""
d = json.loads(raw[len(head):])
for sid, s in d["sections"].items():
    if s.get("type") == "main-collection-banner":
        s["settings"]["heading_tag"] = "h2"
        print("banner", sid, "-> h2")
io.open(P, "w", encoding="utf-8", newline="\n").write(head + json.dumps(d, ensure_ascii=False))
print("chars:", len(head + json.dumps(d, ensure_ascii=False)))
