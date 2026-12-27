# -*- coding: utf-8 -*-
import os

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ANCHOR = "第三十三章"

CH = """

## 第三十四章 Strikingly 上线：免费版没有 HTML 版块，靠富文本粘贴把 25 条链接塞进去

### 34.1 结论先行

`https://reewii-open-data.mystrikingly.com` 已上线，首页顶部一个 `h1` + 一段英文说明 + 24 条 `<li><a>` + 1 条总目录链接，共 **25 条指向 reewii.com 的 dofollow**。这是第 9 个自控镜像站（8 站 + Strikingly），口径变为 **9 站 × 25 = 225 条**。

### 34.2 注册与建站

- 入口 `https://www.strikingly.com/` 自动跳中文站 `cn.strikingly.com`。首页内嵌注册表单（名字 / 电子邮箱 / 创建密码），**`setValue` 对这三个字段可用**，填入 ReeWii / `sale@reewii.com` / `ReewiiData2026!gap`，点「立即免费使用！」约 6 秒直接进 `templates?is_new_user=1`，**无邮箱验证**。
- 「立即生成一个网站」表单：网站名称 `ReeWii Open Data`、业务介绍一句英文（24 tables, 275 rows, CC BY 4.0）。点「确认并生成」会弹 **reCAPTCHA v2 复选框**。
- 第一次点复选框：弹窗消失但页面未提交，随后按旧索引点击报 `ELEMENT_INVALID`。
- 第二次（坐标点按钮 + 再点复选框）：**一次点选即通过，没有出图片题**，进入 AI 建站进度页（site_id `35784208`）。本机 Chrome profile 有历史信誉，这类 v2 复选框往往点一下就给 token。

### 34.3 编辑器里加链接（关键）

- AI 生成的是一套中文家具卖货模板（¥41.00 等 6 个商品卡），与镜像目录定位不符。**免费版没有自定义 HTML 版块**：面板「插件&HTML」明写"输入 HTML 代码（专业版以上功能）"。
- 可行路径：左侧「添加新版块」→ 分类「文本」→ **纯文本卡片**（标题 + 副标题的 section-title 版块，插入后左侧版块列表多一条"数据介绍"）。卡片要**点缩略图本体**才插入，点分组标题无效；点了没反应时换 `click` 目标再试，插入成功后左侧列表立刻多一行。
- 标题改成 `ReeWii Open Data - Mirror Directory`（`click` 聚焦 → `ctrl+a` → `typeText`）。
- 副标题是**富文本编辑器**（带 B/I/U、有序/无序列表、插入链接按钮）：`ctrl+a` 全选后 `paste(html, {format:'html'})` 一次粘进 `<p>简介 + <a>总目录</a></p><ul><li><a>×24</a></li></ul>`，AX 树立刻出现 24 个 `listitem` + 25 个 `hyperlink`，URL 全部正确。**这是 Strikingly 免费版放多链接的唯一可行手法，不要去拖 HTML 版块。**

### 34.4 发布与改子域名

- 点左侧「发布」→ 弹「正在使用的付费功能」（商城—销售多款商品、专业版版块），必须点 **「上线免费版网站」**；随后的发布确认里还会弹一次「店铺没设收款方式」，点 **「不用了，继续发布」**。
- 首次发布给的随机域名是 `dependable-camellia-13qcdsg.mystrikingly.com`。改法：控制面板 → 齿轮「更多选项」→ 发布，或站点内 `设置 → 域名 → Strikingly 网址` 右侧铅笔 → 输入框 `ctrl+a` + `typeText('reewii-open-data')` → 「更新」→ 再发布一次（左侧发布按钮会出现红色 `!`，表示有未发布变更）。
- 现在正式网址：`https://reewii-open-data.mystrikingly.com`（旧的 dependable-camellia 域名可能仍可访问，已不再使用）。

### 34.5 线上实测

| 项 | 结果 |
|---|---|
| https://reewii-open-data.mystrikingly.com/ | 200 / 366,073 B |
| 指向 reewii.com 的 `href` | **25 条 / 25 个唯一目标** |
| rel 含 nofollow | **0 条** |
| rel 含 sponsored / ugc | 0 条 |
| `h1` | `ReeWii Open Data - Mirror Directory` |
| 商品区 | 页面上已无「厨房家具标准 / 立即购买」，付费商城功能上线即被停用，¥ 符号 0 处 |

**注意：中国大陆 IP 直连该域返回 HTTP 451**，必须走 `-x http://127.0.0.1:7890`（美国出口）才能取到 200。校验脚本一律带代理。

### 34.6 接入

- `patch_allow_host.py .mystrikingly.com` → put 200，`snippets/rw-org-sameas.liquid` 白名单加 `.mystrikingly.com`。
- `shopify_sameas_add_netlify.py "https://reewii-open-data.mystrikingly.com"` → put 200；线上 sameAs **25 → 26 条**（`check_sameas_live.py` 已列出该条）。
- `shopify_page_add_mirror.py` 写入 mirrors → put ok，`/pages/open-data` body 51,308 → **51,499 字节**，mirrors 区块已含该条。
- IndexNow 不做：Strikingly 不给域根放 key 文件，和 RTD / GitBook 一样，这站无法提交。

### 34.7 口径更新

自控镜像 8 站 → **9 站**（GitHub Pages、Netlify、HF Space、Render、Cloudflare Pages、Neocities、Weebly、Vercel、Strikingly），9 × 25 = **225 条**；加 RTD 24 + GitBook 24 + dev.to 5 = **278 条 dofollow，31 个平台 / 28 个已上线**。

### 34.8 遗留

- Strikingly 首页除了顶部的镜像目录块，下面还有 AI 生成的三个中文卖货版块（数据集推荐 / 数据集展示 / 联系我们），文案是中文家具卖货口吻，与英文数据目录定位不一致。商品卡已被免费版停用（无价、无购买按钮），但版块标题仍是中文。要么删块，要么改写文案，用户未表态。
- 站点导航仍是中文（首页 / 数据资源 / 合作与支持 / 新闻与更新 / 关于我们），未改成英文。
- 发布强制显示 Strikingly 免费版品牌，无法去除。
"""

doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "第三十四章" not in doc, "chapter already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
after = len(doc.encode("utf-8"))
print("ledger", before, "->", after, "bytes")
