# -*- utf-8 -*-
import io, re
x = io.open("dist/llmsfull.html", encoding="utf-8", errors="ignore").read()
print("chars", len(x))
print("first 200:", x[:200].replace("\n", " "))
print("sections:")
for line in x.splitlines():
    if line.startswith("#"):
        print("  ", line[:100])
print("calculator mentions", x.count("calculator"), "| open-data", x.count("open-data"))
