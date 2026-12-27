# -*- coding: utf-8 -*-
import io, os, re
root = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
pat = re.compile(r"[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}")
tok = re.compile(r"(ZENODO[_A-Z]*|zenodo_token|access_token|TOKEN)\s*[=:]\s*['\"]?([A-Za-z0-9\-_.]{20,})", re.I)
for dp, dn, fn in os.walk(root):
    if ".git" in dp:
        continue
    for f in fn:
        if not f.lower().endswith((".mjs", ".js", ".py", ".env", ".json", ".ps1", ".txt", ".md")):
            continue
        p = os.path.join(dp, f)
        try:
            s = io.open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for m in tok.finditer(s):
            print(os.path.relpath(p, root), "|", m.group(1), "|", m.group(2)[:14] + "..." + str(len(m.group(2))))
