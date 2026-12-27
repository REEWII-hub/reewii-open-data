# -*- coding: utf-8 -*-
PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ANCHOR = "第三十四章"

CH = """

## 第三十五章 Google Sites 上线：25 条 dofollow，服务端就能抓到

### 35.1 结论先行

`https://sites.google.com/view/reewii-open-data` 已公开发布，一页到底：页面标题 `ReeWii Open Data - Mirror Directory` + 一段英文说明 + 24 条表格链接 + 1 条总目录链接，共 **25 条指向 reewii.com 的 dofollow**。这是第 10 个自控镜像站，口径变为 **10 站 × 25 = 250 条**。

### 35.2 为什么选它

- 域 `sites.google.com` 属于 google.com，权重顶格；免费、无广告、无强制品牌条。
- **注册环节为零**：直接用 Brand (ReeWii) profile 里已登录的 Google 账号（`reewiiin@gmail.com`），不用邮箱验证、不用人机验证。
- 最关键的实测差别：Strikingly / Weebly 那类站是 JS 拼装，curl 抓下来链接可能不在 HTML 里；**Google Sites 的正文链接直接出现在服务端返回的 HTML 里**（25 条 `href` 全部命中），爬虫抓取成本最低。

### 35.3 建站步骤

1. `https://sites.google.com/new` → 模板页点「知道了」→ 选**空白网站**卡片（不是下面那些模板）。
2. 顶部文档名（`edit` identifier `i3`）改成 `ReeWii Open Data`；页眉「网站名称」（占位"输入网站名称"）也填 `ReeWii Open Data`；页面标题 `您的页面标题` 改成 `ReeWii Open Data - Mirror Directory`。
3. 右侧「插入」→「文本框」插入正文块；正文空白处先点一下再点插入，块会落在页眉下方。
4. 在文本框里 `ctrl+a` 全选 → `paste(html, {format:'html'})` 粘 `<p>说明 + 总目录链接</p><ul><li><a>×24</a></li></ul>`。**AX 树立刻出现 24 个 `listitem` + 24 个 `hyperlink`，链接被完整保留**，不用手动逐条插入。
5. 默认字号 11 太小：`click` 文本框 → `ctrl+a` → 点字号 `combobox` → `ctrl+a` → `typeText('14')` → `Return`。
6. 「发布」→ 弹「发布到网络」：网址自动带出 `reewii-open-data`（可直接用，也可改），可见性默认「任何人」，**「要求公共搜索引擎不显示我的网站」保持不勾**（勾了等于自废索引）→ 点「发布」。出现「您的网站已成功发布」。

### 35.4 线上实测

| 项 | 结果 |
|---|---|
| https://sites.google.com/view/reewii-open-data | 200 / 121,208 B |
| `href` 指向 reewii.com | **25 条**（`reewii.com` 出现 25 次，无重复计数） |
| `nofollow` | **0** |
| `<meta name="robots">` | 不存在（没有 noindex） |
| `rel=canonical` | 不存在，不会被指到别处 |
| 抓取方式 | 走 7890 代理（`sites.google.com` 大陆直连不通） |

### 35.5 接入

- `patch_allow_host.py .google.com` → put 200（白名单必须加这一条，`sites.google.com/view/xxx` 才会被 sameAs 渲染器放行）。
- `shopify_sameas_add_netlify.py "https://sites.google.com/view/reewii-open-data"` → put 200，线上 sameAs **26 → 27 条**（`check_sameas_live.py` 已列出该条）。
- `shopify_page_add_mirror.py` → put ok，`/pages/open-data` body 51,499 → **51,691 字节**。
- IndexNow 不做：Google Sites 不提供放 key 文件的入口。

### 35.6 这一段踩到的浏览器坑（写得细，下次直接照做）

- **Strikingly 窗口被最小化后，`getApp` 抓不到它**，`gcu.getApp(app, 数字 windowId)` 的第二个参数**不生效**（永远返回默认窗口）；`gcu.listWindows` 需要传 app 字符串 `gcu.listWindows('Chrome.UserData.Profile1')`。
- 用 `Start-Process chrome.exe --profile-directory=Profile1 --new-window URL` 打开的新窗口是**另一个叫「您的 Chrome」的 profile，没登录任何 Google 账号**，跳到了 Google 登录页 —— 不是 Brand (ReeWii)。**别再用这条命令绕导航。**
- 正确做法：先用 PowerShell `Get-Process chrome | Where MainWindowHandle -ne 0 | CloseMainWindow()` 关掉那些多余窗口（GitBook 回调弹窗、登录窗口），**剩下的 Brand 窗口会自动成为 MainWindow 并恢复显示**，再 `getApp` 就能拿到有登录态的那个。
- Google Sites 的标题/名称都是 `contenteditable`：**直接 `typeText` 是追加而不是替换**，第一次把网站名写成了 `ReeWii OpenReeWii Open Data Da`。正确序列是 `click` → `ctrl+a` → `BackSpace` → `typeText` → `Return`。

### 35.7 口径更新

自控镜像 **9 站 → 10 站**（GitHub Pages、Netlify、HF Space、Render、Cloudflare Pages、Neocities、Weebly、Vercel、Strikingly、Google Sites），10 × 25 = **250 条**；加 RTD 24 + GitBook 24 + dev.to 5 = **303 条 dofollow，32 个平台 / 29 个已上线**。
"""

doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "第三十五章" not in doc, "already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
print("ledger", before, "->", len(doc.encode("utf-8")), "bytes")
