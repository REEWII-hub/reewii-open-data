# -*- utf-8 -*-
import io
t = io.open("theme_snapshot/pdp/layout__theme.liquid", encoding="utf-8").read()
i = t.find("template.name == 'collection'")
print(t[i - 600:i + 1400])
