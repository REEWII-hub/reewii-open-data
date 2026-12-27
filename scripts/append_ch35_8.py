# -*- coding: utf-8 -*-
PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ANCHOR = "### 35.7 口径更新"
CH = """
### 35.8 补实体段：页内写明香港注册地址

- 目的：Google Sites 这一页是 google.com 域下的公共页，在里面写明 `TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong`，等于又多一处"域名 - 品牌 - 香港实体 - 地址"的同页共现，对 GEO 的实体一致性是白给的加分（sameAs 里 Crunchbase 那条也指同一主体）。
- 做法：不新增文本框，直接在原有文本框里 `ctrl+a` 全选后重新 `paste` 整段 HTML，末尾多带一个 `<p>`：
  `ReeWii is a data program of TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong. Dataset licensed CC BY 4.0.`
  整段重写比"把光标挪到末尾再敲字"可靠，链接也不会因为局部编辑被打断。
- 发布流程有个坑：**再次点右上「发布」不会直接发布**，会弹「查看更改并发布」对比面板（左草稿 / 右已发布，上次发布时间写在标题右侧），必须再点**面板里的「发布」按钮**才真正上线。第一次没点面板按钮时页面显示"上次发布时间：3 分钟前"，改动并未生效。
- 线上复测（走 7890 代理）：200 / **120,382 B**；`href` 指 reewii.com **仍为 25 条 / 25 唯一目标**；`nofollow` 0；实体串 `TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong` 命中 1 次；`name="robots"` 0 次（依旧没有 noindex）。
- 小瑕疵：粘贴后列表末尾残留一个空项目符号（空 `<li>`），页面上是最后一行一个孤立的圆点。不影响链接与索引，暂不处理；若以后要清，进文本框把光标放到该行行首按两次 `BackSpace` 即可。
"""
doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "### 35.8" not in doc, "already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + "\n" + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
print("ledger", before, "->", len(doc.encode("utf-8")), "bytes")
