# -*- coding: utf-8 -*-
"""打印首页模板的 section 顺序，以及 faq section 的 schema（block 类型与字段）。"""
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
raw = io.open(os.path.join(SNAP, "templates__index.json"), encoding="utf-8").read()
raw2 = re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S)
d = json.loads(raw2)
print("首页 section 数:", len(d.get("sections", {})))
for i, (k, v) in enumerate(d["sections"].items(), 1):
    print("%2d %-28s %-34s blocks=%d" % (i, k, v.get("type"), len(v.get("blocks", {}))))
print("\norder:", d.get("order"))

faq = io.open(os.path.join(SNAP, "sections__faq.liquid"), encoding="utf-8").read()
m = re.search(r"\{%-?\s*schema\s*-?%\}(.*?)\{%-?\s*endschema\s*-?%\}", faq, re.S)
sch = json.loads(m.group(1))
print("\n=== faq schema name:", sch.get("name"))
blocks = sch.get("blocks") or []
for bv in blocks:
    st = bv.get("settings") or []
    keys = [s.get("id") for s in st] if isinstance(st, list) else list(st.keys())
    print("  block %s name=%s settings=%s" % (bv.get("type"), bv.get("name"), keys))
st = sch.get("settings") or []
print("settings:", [s.get("id") for s in st] if isinstance(st, list) else list(st.keys()))
presets = sch.get("presets") or []
print("presets:", json.dumps(presets, ensure_ascii=False)[:900])
