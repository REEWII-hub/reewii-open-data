# -*- utf-8 -*-
"""Route the living-room collection template through the hero (H1) branch."""
import io, re

P = "theme_snapshot/pdp/layout__theme.liquid"
t = io.open(P, encoding="utf-8").read()
OLD = "{% if template.suffix == blank or template.suffix == 'small-collection' %}{% render 'rw-collection-hero' %}"
NEW = "{% if template.suffix == blank or template.suffix == 'small-collection' or template.suffix == 'living-room' %}{% render 'rw-collection-hero' %}"
assert OLD in t, "branch line not found"
t = t.replace(OLD, NEW, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("chars:", len(t))
print([l for l in t.splitlines() if "rw-collection-hero" in l][0][:240])
