# -*- utf-8 -*-
import io, sys

path = sys.argv[1]
needles = sys.argv[2:]
h = io.open(path, encoding="utf-8", errors="ignore").read()
print("chars", len(h))
for n in needles:
    print("  %-28s %d" % (n, h.count(n)))
