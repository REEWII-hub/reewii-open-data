# -*- coding: utf-8 -*-
"""把新生成的 Zenodo token 落盘（勿提交）"""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
tok = "6UIyCWMAwCtn8kRugpwFVvNHmjHawYWv9kqgWcm5TCjEVzSMTtLehN110oXN"
p = os.path.join(ROOT, ".zenodo_token")
io.open(p, "w", encoding="utf-8", newline="\n").write(tok + "\n")
print("written", p, os.path.getsize(p), "bytes")
print("len", len(tok))
