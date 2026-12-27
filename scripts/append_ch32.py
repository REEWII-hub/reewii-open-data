# -*- coding: utf-8 -*-
import io, os

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ANCHOR = "Neocities"

CH = """

## 第三十二章 Weebly（Square 体系）上线：25 条 dofollow + sameAs 25

### 32.1 注册链路的实际形态

`https://www.weebly.com/signup` 已重定向到 `https://app.squareup.com/signup?app=weebly&...`，标题 "Square US | Sign up for your free account"。注册即创建 Square 账号，账号建完后跳 `weebly.com/app/front-door/users/156680596/getting-started`（Brand: ReeWii）。

填表要点：Email / Password 为 React 受控输入，AX `setValue` 报 `set_value failed`，必须 `click(索引)` 聚焦后再 `typeText`，且要在同一轮里回读 Value 确认真的写进去了（坐标点击 + typeText 那次两个框都还是空占位，属于"看起来点了、其实没输入"）。reCAPTCHA Enterprise 为隐形模式，本次未弹挑战。

### 32.2 分支与域名

分岔页两选一：左边 "I want a business website → Try Square Online"，右边 "I want a personal website → Try Weebly Websites"。必须走右边，因为 Square Online 免费站挂在 `*.square.site`，拿不到 weebly.com 的域权重。

主题选 Business 第一套（Olivia Misa 模板）→ Start Editing → 编辑器弹 "Select your domain name"，输入 `reewii-open-data` 后出现 SUBDOMAIN 分区 `reewii-open-data.weebly.com`（Free with Weebly branding）→ Choose。付费域名（.com/.net/.org）不作为选项，避免订阅。

### 32.3 建页与写内容（关键踩坑）

Weebly 免费站不能上传 HTML 文件，左侧元素库也不接受自动化拖拽 —— `drag()` 连试两次，元素只是被"拿起"又复位（HTML5 dragstart 未触发）。可行路径是借用页面自带的文本块：

1. Pages → `+` → Standard Page → PAGE NAME 填 `Open Data` → 勾 Hide in Navigation → Done
2. 单击页面里的 "Click here to edit." 选中块，**再单击同一处文字**才进入富文本编辑（出现 B/I/U 工具条、块变空）
3. 直接 `paste(html, {format:'html'})`，一次写入 `<h2>` + 段落 + 24 条 `<li><a>` + 总目录链接，链接全部保留
4. 点 Publish → 等待 "Website Published!"

顺序错了会白干：块未进入富文本编辑态时粘贴无效，页面原样保留 "Click here to edit."。

### 32.4 线上实测

| 项 | 结果 |
|---|---|
| https://reewii-open-data.weebly.com/open-data.html | 200 / 31,670 B |
| 指向 reewii.com 的出链 | 25 条，25 个唯一目标（24 数据页 + /pages/open-data） |
| rel 含 nofollow 的条数 | 0 |
| sitemap.xml | 200，含 open-data.html / index.html / shop / about / updates / contact |
| robots.txt | 200，含 Sitemap 声明 |

### 32.5 并入实体与站内镜像

- 白名单：新增脚本 `scripts/patch_allow_host.py`（任意后缀复用），插入 `.weebly.com`，put 200，备份 `dist/shopify-backup/rw-org-sameas.liquid.bak_weebly`
- sameAs 数据源：追加 `https://reewii-open-data.weebly.com/open-data.html`，线上实测 count 24 → **25**
- mirrors：`/pages/open-data` 追加一条 "Weebly - HTML page mirror"，页面 51,087 → **51,308 B**，linked: True

### 32.6 口径更新

自控镜像由 6 站变 **7 站**：GitHub Pages、Netlify、HF Space、Render、Cloudflare Pages、Neocities、Weebly。7 × 25 = **175 条**；加 RTD 24 + GitBook 24 + dev.to 5 = **228 条 dofollow，29 个平台 / 26 个已上线**。

### 32.7 遗留

- 首页仍是模板残留：hero 大字 "Click here to edit."、PRACTICE 文案，导航指向空白的 Shop / About / Updates / Contact。抓取时会被看到，属于站点质量问题，但承诺的 25 条出链在 /open-data.html 上已完整生效。
- IndexNow 不可行：Weebly 域根无法放置 key 文件。
- 该站只有这一个正经页面，后续不再往里堆第二个导流页（与 Neocities 同一自律边界）。
"""

doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "第三十二章" not in doc, "chapter already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
after = len(doc.encode("utf-8"))
print("ledger", before, "->", after, "bytes")
