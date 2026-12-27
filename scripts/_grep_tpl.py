# -*- coding: utf-8 -*-
import io, re, sys
raw = io.open(sys.argv[1], encoding="utf-8-sig").read()
for kw in sys.argv[2:]:
    print(kw, "->", raw.count(kw))
print("types:", sorted(set(re.findall(r'"type"\s*:\s*"([^"]+)"', raw)))
