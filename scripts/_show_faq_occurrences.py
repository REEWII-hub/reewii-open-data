# -*- utf-8 -*-
import io, re, sys
x = io.open(sys.argv[1], encoding="utf-8", errors="ignore").read()
for m in re.finditer(r"FAQPage", x):
    s = max(0, m.start() - 300); e = min(len(x), m.end() + 200)
    print("=" * 70)
    print(x[s:e].replace("\n", " ")[:600])
print("h2 count:", len(re.findall(r"<h2", x)))
for m in re.finditer(r"(?i)frequently asked", x):
    print("---", x[max(0, m.start()-120): m.start()+160].replace("\n", " "))
