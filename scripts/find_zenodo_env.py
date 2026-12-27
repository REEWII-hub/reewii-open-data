# -*- coding: utf-8 -*-
import io, os, re
base = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
hits = 0
for dp, dn, fn in os.walk(base):
    if any(x in dp for x in (".venv", "node_modules", ".git", "site-packages")):
        continue
    for f in fn:
        if not (f.lower() == ".env" or f.lower().endswith(".env") or "zenodo" in f.lower()):
            continue
        p = os.path.join(dp, f)
        try:
            s = io.open(p, encoding="utf-8-sig", errors="ignore").read()
        except Exception:
            continue
        for line in s.splitlines():
            if "ZENODO" in line.upper() and "=" in line:
                k, v = line.split("=", 1)
                print(os.path.relpath(p, base), "|", k.strip(), "| len", len(v.strip()))
                hits += 1
print("hits", hits)
