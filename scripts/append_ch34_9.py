# -*- coding: utf-8 -*-
PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ANCHOR = "### 34.8 遗留"
CH = """
### 34.9 收尾：删掉 AI 生成的商城版块后的线上复测（2026-12-18）

- 编辑器左侧版块列表里，选中版块后点该行的 `×` → 弹「你确定要删除网站的商城版块吗？」→ 点「确定」，卖货区（厨房家具标准 ¥41.00 等 6 个商品卡）整块移除。左侧版块列表从 5 条降到 4 条（公司简介横幅 / 数据集展示 / 数据介绍 / 联系我们）。
- 删除后重新发布仍会弹「正在使用的付费功能」（这次只剩"专业版版块"一项），点「上线免费版网站」即完成，不再出现收款方式那一问。
- 线上复测（走 7890 代理）：200 / **347,512 B**（原 366,073 B，少 18,561 B，正是商城版块的体积），「最新数据集」出现 0 次，`Mirror Directory` 出现 2 次，**指向 reewii.com 的 href 仍为 25 条，nofollow 仍为 0**。结论：删块没有伤到链接。
- 尝试删除「公司简介横幅」时，左侧列表该行的 `×` 点击未生效（`click` 落在文字上而非按钮），横幅仍在；判断为 hover 态按钮命中问题，留待下次用「编辑版块 → 设置 → 隐藏/显示版块」路径处理。
"""
doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "### 34.9" not in doc, "already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + "\n" + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
print("ledger", before, "->", len(doc.encode("utf-8")), "bytes")
