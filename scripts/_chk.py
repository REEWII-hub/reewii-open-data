import io
p=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
t=io.open(p,encoding="utf-8").read()
i=t.index("## §36.85")
seg=t[i:i+400]
print(seg)
print("---- 36.84 表行数:", t.count("| 定性（无表） |")+t.count("| lighting"))
