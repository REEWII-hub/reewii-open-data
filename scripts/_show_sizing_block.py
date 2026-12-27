# -*- utf-8 -*-
"""Print the rendered sizing-references block from a saved article HTML."""
import io, re

t = io.open("dist/art1.html", encoding="utf-8").read()
i = t.find("rw-sizing-refs")
print("index", i)
print(re.sub(r"\s+", " ", t[i - 200: i + 900]))
print("--- hrefs near block")
seg = t[i: i + 1200]
for m in re.finditer(r'href="([^"]+)"', seg):
    print("  ", m.group(1))
