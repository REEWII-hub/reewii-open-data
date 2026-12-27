# -*- utf-8 -*-
"""只跑站外副本断言，验证新增 pypi 条目是否 PASS。"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import check_version_consistency as C

ver, vsrc = C.truth_version()
nt, nr = C.truth_counts()
print("truth:", ver, vsrc, nt, nr)
rows = C.check_offsite(ver, nt, nr)
bad = 0
for r in rows:
    print("%-16s %s %s" % (r["site"], "PASS" if r["ok"] else "FAIL", "" if r["ok"] else r["issues"][:3]))
    bad += 0 if r["ok"] else 1
print("%d/%d PASS" % (len(rows) - bad, len(rows)))
