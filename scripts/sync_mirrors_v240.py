# -*- coding: utf-8 -*-
"""7 个镜像站同步 v2.4.0：补照明 CSV、DATA 数组、表数口径、sitemap 日期。"""
import glob, io, os, re, shutil

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
CSV = os.path.join(ROOT, "data", "lighting-placement.csv")
LI = ('    <li><a href="https://reewii.com/pages/lighting-placement" target="_blank" rel="noopener">'
      'Lighting Placement Heights</a> <span class="n">12 rows</span></li>')
DATA_ITEM = ('{"key": "lighting-placement", "name": "Lighting Placement Heights", '
             '"home": "https://reewii.com/pages/lighting-placement", "rows": 12}, ')

for d in sorted(glob.glob(os.path.join(ROOT, "dist", "mirrors", "*"))):
    host = os.path.basename(d)
    # 1. CSV
    shutil.copyfile(CSV, os.path.join(d, "data", "lighting-placement.csv"))
    # 2. index.html
    p = os.path.join(d, "index.html")
    h = io.open(p, encoding="utf-8").read()
    n0 = h.count("lighting-placement")
    h = h.replace("Browse 24 open tables", "Browse 25 open tables")
    h = h.replace('"24 tables of US furniture', '"25 tables of US furniture')
    h = h.replace("<li><b>24</b>tables</li>", "<li><b>25</b>tables</li>")
    h = h.replace("<li><b>275</b>rows</li>", "<li><b>287</b>rows</li>")
    h = h.replace("All 24 tables and their field dictionaries", "All 25 tables and their field dictionaries")
    h = h.replace("10.5281/zenodo.25290889", "10.5281/zenodo.25448057")
    if LI not in h and '</ul>\n</section>' in h:
        h = h.replace('  </ul>\n</section>', LI + '\n  </ul>\n</section>', 1)
    m = re.search(r'const DATA = \[', h)
    if m and '"lighting-placement"' not in h:
        h = h[:m.end()] + DATA_ITEM + h[m.end():]
    io.open(p, "w", encoding="utf-8", newline="\n").write(h)
    # 3. sitemap
    sp = os.path.join(d, "sitemap.xml")
    if os.path.exists(sp):
        s = io.open(sp, encoding="utf-8").read().replace("<lastmod>2", "<lastmod>2")
        s = re.sub(r"<lastmod>[^<]+</lastmod>", "<lastmod>2026-12-20</lastmod>", s)
        io.open(sp, "w", encoding="utf-8", newline="\n").write(s)
    print("%-9s index %d chars | lighting refs %d -> %d | csv %d B" % (
        host, len(h), n0, h.count("lighting-placement"), os.path.getsize(os.path.join(d, "data", "lighting-placement.csv"))))
