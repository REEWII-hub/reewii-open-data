# -*- utf-8 -*-
import io
x = io.open("dist/llms.html", encoding="utf-8", errors="ignore").read()
i = x.find("## Calculators")
j = x.find("## Decision pages")
print(x[i:j])
