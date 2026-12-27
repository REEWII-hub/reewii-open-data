# -*- utf-8 -*-
import io, re
x = io.open("dist/llms.html", encoding="utf-8", errors="ignore").read()
print("chars", len(x))
for line in x.splitlines():
    if line.startswith("## ") or line.startswith("# "):
        print(line)
print("--- calculator mentions:", len(re.findall(r"calculator", x)))
print("--- open-data mentions:", x.count("/pages/open-data"))
