# -*- coding: utf-8 -*-
import io, os, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ADD = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\ledger_append_36_72.md"

with io.open(LEDGER, "r", encoding="utf-8") as f:
    cur = f.read()

with io.open(ADD, "r", encoding="utf-8") as f:
    add = f.read()

marker = "<!-- §36.72 -->"
if marker in cur:
    print("ALREADY_APPENDED")
    sys.exit(0)

before = len(cur)
# 保持台账原有风格：两空行后接新章节
cur = cur.rstrip("\n") + "\n\n\n" + add.strip("\n") + "\n"
with io.open(LEDGER, "w", encoding="utf-8", newline="\n") as f:
    f.write(cur)

print("OK before=%d after=%d delta=%d" % (before, len(cur), len(cur) - before))
print("has_36_72=", "## §36.72" in cur)
