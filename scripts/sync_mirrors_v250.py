# -*- coding: utf-8 -*-
"""把仓库侧镜像源（docs/index.html、docs/llms.txt、镜像 edition note）升到 v2.5.0 / 28 表 331 行 496 列。

用法: python scripts/sync_mirrors_v250.py [--apply]
"""
import io, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
VER, NT, NR, NC, DATE = "2.5.0", 28, 331, 496, "2026-12-27"

NEW_TABLES = [
    ("sectional-sofa-depth", "Sectional Sofa Depth and Room Fit", 14),
    ("bunk-bed-clearance", "Bunk Bed Clearance and Guardrail", 14),
    ("outdoor-cover-size", "Outdoor Furniture Cover Size", 16),
]


def rd(p):
    return io.open(p, encoding="utf-8", newline="").read()


def wr(p, s):
    io.open(p, "w", encoding="utf-8", newline="").write(s)


# ------------------------------------------------------------- docs/index
idx_path = os.path.join(ROOT, "docs", "index.html")
h = rd(idx_path)
before = len(h)
h = h.replace("Browse 25 open tables", "Browse %d open tables" % NT)
h = h.replace("<b>25</b>tables", "<b>%d</b>tables" % NT)
h = h.replace("<b>287</b>rows", "<b>%d</b>rows" % NR)
h = h.replace("Release 2.4.0, 331 rows", "Release %s, %d rows" % (VER, NR))

anchor = "Lighting Placement Heights</a> <span class=\"n\">12 rows</span></li>"
if anchor in h:
    items = "".join(
        '\n<li><a href="https://reewii.com/pages/%s" target="_blank" rel="noopener">%s</a> '
        '<span class="n">%d rows</span></li>' % (k, n, r) for k, n, r in NEW_TABLES)
    h = h.replace(anchor, anchor + items, 1)
    print("[docs/index] +3 table links")
else:
    print("[docs/index] !! anchor missing")

stale = [m.group(0) for m in re.finditer(r"25 (?:open )?tables|<b>25</b>|<b>287</b>|2\.4\.0", h)]
print("[docs/index] remaining stale:", stale, "| %d -> %d chars" % (before, len(h)))
if APPLY:
    wr(idx_path, h)

# --------------------------------------------------------------- docs/llms
ll_path = os.path.join(ROOT, "docs", "llms.txt")
t = rd(ll_path)
t2 = t.replace("331 rows, 438 columns", "331 rows, %d columns" % NC)
if "sectional-sofa-depth.csv" not in t2:
    ins = "".join(
        "- [%s](https://reewii-hub.github.io/reewii-open-data/data/%s.csv)\n" % (n, k)
        for k, n, _ in NEW_TABLES)
    t2 = t2.replace("\n## Machine-readable", ins + "\n## Machine-readable", 1)
print("[docs/llms] %d -> %d chars" % (len(t), len(t2)))
for probe in ("438", "275", "24 tables", "2.2.0", "25290889"):
    if probe in t2:
        print("   !! stale:", probe)
if APPLY:
    wr(ll_path, t2)

# ---------------------------------------------------- mirror edition notes
dm_path = os.path.join(ROOT, "scripts", "differentiate_mirrors.py")
d = rd(dm_path)
reps = [
    ('Release 2.4.0, 287 rows, CC BY 4.0.', 'Release %s, %d rows, CC BY 4.0.' % (VER, NR)),
    ('Same 25 tables, same 287 rows', 'Same %d tables, same %d rows' % (NT, NR)),
    ('Data version 2.4.0, 438 columns', 'Data version %s, %d columns' % (VER, NC)),
    ('the 25 tables ', 'the %d tables ' % NT),
    ('release 2.4.0, CC BY 4.0', 'release %s, CC BY 4.0' % VER),
    ('287 rows, 438 columns', '%d rows, %d columns' % (NR, NC)),
    ('TODAY = "2026-12-25"', 'TODAY = "%s"' % DATE),
]
for old, new in reps:
    n = d.count(old)
    print("[differentiate] %-40s x%d" % (old[:40], n))
    d = d.replace(old, new)
if APPLY:
    wr(dm_path, d)

# --------------------------------------------------------------- data copy
src_data = os.path.join(ROOT, "data")
targets = [os.path.join(ROOT, "docs", "data"),
           os.path.join(ROOT, "render-site", "data"),
           os.path.join(ROOT, "hf", "data") if os.path.isdir(os.path.join(ROOT, "hf")) else None]
targets += [os.path.join(ROOT, "dist", "mirrors", s, "data") for s in ("ghpages", "netlify", "vercel",
                                                                      "cfpages", "neocities", "render", "hf")]
for dst in [x for x in targets if x]:
    if not os.path.isdir(dst):
        print("[data] skip (missing dir)", dst)
        continue
    for k, _, _ in NEW_TABLES:
        for ext in (".csv", ".json"):
            s = os.path.join(src_data, k + ext)
            if APPLY:
                shutil.copy2(s, os.path.join(dst, k + ext))
            print("[data] %s <- %s" % (os.path.basename(dst), k + ext))

print("\n[done] apply =", APPLY)
