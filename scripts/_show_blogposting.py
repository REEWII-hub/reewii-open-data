# -*- utf-8 -*-
import io, re, sys
x = io.open(sys.argv[1], encoding="utf-8", errors="ignore").read()
for m in re.finditer(r"BlogPosting", x):
    print("=" * 60)
    print(x[max(0, m.start() - 220): m.start() + 120].replace("\n", " ")[:340])
