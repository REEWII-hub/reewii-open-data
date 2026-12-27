# -*- utf-8 -*-
"""测 figshare 条目在巡检口径下是否 PASS（它是「16 表快照 + superseded」历史语境）。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import check_version_consistency as C

ver, vsrc = C.truth_version()
nt, nr = C.truth_counts()
C.OFFSITE = [("figshare", "https://doi.org/10.6084/m9.figshare.35336998", True, "")]
for r in C.check_offsite(ver, nt, nr):
    print(r["site"], "PASS" if r["ok"] else "FAIL")
    for i in r["issues"]:
        print("   -", i)
