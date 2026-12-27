# -*- utf-8 -*-
"""精简 templates/page.json：只保留 main + rw_webpage_schema + rw_style_faq + rw_faq_schema_only。
其余 18 个营销 section（banner Living Room Ideas / 商品橱窗 / featured blog）全部移除，
因为它们只被 6 个数据与引用类页面继承，属于主题串味。
用法: python scripts/slim_page_json.py           # 只生成并打印 diff 概览
      python scripts/slim_page_json.py --apply   # 通过 _push_theme_file.py 推送
"""
import io, json, re, subprocess, sys, os

SRC = "dist/theme_snapshot/templates__page.live.json"
OUT = "dist/theme_snapshot/templates__page.slim.json"
KEEP = ["main", "rw_webpage_schema", "rw_style_faq", "rw_faq_schema_only"]

raw = io.open(SRC, encoding="utf-8").read()
head_comment = ""
m = re.match(r"^\s*/\*.*?\*/\s*", raw, re.S)
if m:
    head_comment = m.group(0)
body = raw[m.end():] if m else raw
tpl = json.loads(body)

sections = tpl["sections"]
missing = [k for k in KEEP if k not in sections]
if missing:
    raise SystemExit("缺少 section: %s" % missing)

dropped = [k for k in tpl["order"] if k not in KEEP]
extra = [k for k in sections if k not in KEEP]

new = {"sections": {k: sections[k] for k in KEEP}, "order": KEEP}
out = head_comment + json.dumps(new, ensure_ascii=False, indent=2)
io.open(OUT, "w", encoding="utf-8").write(out)

print("原 order:", len(tpl["order"]), "个 section")
print("移除:", len(dropped), dropped)
print("保留:", KEEP)
print("原 bytes %d -> 新 bytes %d" % (len(raw), len(out)))
for k in KEEP:
    print("  %-22s type=%s settings_keys=%d" % (k, sections[k].get("type"), len(sections[k].get("settings") or {})))

if "--apply" in sys.argv:
    r = subprocess.run([sys.executable, "scripts/_push_theme_file.py", "templates/page.json",
                        OUT, "--apply"], capture_output=True, text=True)
    print("push rc=", r.returncode)
    print(r.stdout[-3000:])
    print(r.stderr[-1500:])
