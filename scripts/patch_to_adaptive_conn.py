# -*- coding: utf-8 -*-
"""Rewrite hardcoded proxy connections to the shared adaptive connector."""
import glob, io, re

pat = re.compile(r'C = http\.client\.HTTPSConnection\("127\.0\.0\.1", 7890, context=CTX'
                 r'(?:, timeout=\d+)?\); C\.set_tunnel\(SHOP, 443\)')

for f in sorted(glob.glob("*.py")):
    s = io.open(f, encoding="utf-8").read()
    if "set_tunnel" not in s:
        continue
    s2, cnt = pat.subn(lambda m: "import rwsock; C = rwsock.connect(SHOP, CTX)", s)
    if cnt:
        io.open(f, "w", encoding="utf-8").write(s2)
        print("patched", f, cnt)
    else:
        print("NO-MATCH", f)
