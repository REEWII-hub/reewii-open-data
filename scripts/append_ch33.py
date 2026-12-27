# -*- coding: utf-8 -*-
import os

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
ANCHOR = "第三十二章"

CH = """

## 第三十三章 Vercel 上线：token 原来早就建好了

### 33.1 结论先行

上一轮记的"Create Token 触发邮箱验证、`568250` 判无效"其实是没走完，**token 已经在 6 小时前建成**：Vercel 后台 `vercel.com/account/settings/tokens` 里能直接看到 `reewii-deploy`（Access token，Manually created for reewii team，创建 6h 前，过期 2027-12-18）。本地 `reewii-open-data\\.vercel_token` 也早已存在且可用（60 字符，`vcp_` 前缀）。所以这一步不需要再折腾验证码。

### 33.2 部署

`python scripts\\vercel_deploy.py`（读 `.vercel_token`，内联 base64 上传 `dist/hf-space`，走 7890 代理）：

| 项 | 结果 |
|---|---|
| 上传 | 28 个文件 / 144,520 字节 |
| POST deployments | 200 |
| deployment id | `dpl_CWSMioh3vfyaRcdt82XtTGf7fBJt` |
| projectId | `prj_zvuFbrTluYaavDoTGc7LPhi8HMau`（team slug `reewii`） |
| readyState | INITIALIZING → READY |
| 正式 alias | `https://reewii-open-data-explorer.vercel.app` |

### 33.3 线上实测

| 项 | 结果 |
|---|---|
| https://reewii-open-data-explorer.vercel.app/ | 200 / 18,877 B |
| `href` 总数 | 32 |
| 指向 reewii.com | 26 条，25 个唯一目标（`/pages/open-data` 出现 2 次：正文一处 + 页脚一处） |
| rel 含 nofollow | **0 条** |
| 其他外链（均属正常引用） | doi.org/10.5281/zenodo.25290889、doi.org/10.7910/DVN/QESCI5、GitHub 仓库、Kaggle |
| IndexNow key 文件 | `/d4b1bcc7dd97cab1e7df37a983230f51.txt` 200，内容与 key 一致 |
| robots.txt | 200 |

IndexNow 提交：`api.indexnow.org` → 200，`www.bing.com/indexnow` → 200（这是能做到域根放 key 的少数免费站之一，Cloudflare Pages / Vercel / Netlify / Render / GitHub Pages / Neocities 都能提）。

### 33.4 接入

- sameAs 白名单 `.vercel.app` 早已在列（`snippets/rw-org-sameas.liquid`），且 `https://reewii-open-data-explorer.vercel.app` 早就在 sameAs 数据源里占位 —— 本轮未改主题，现在这条占位变成了真实可访问的 25 条 dofollow，不需要再 add。
- 站内 `/pages/open-data` 的 mirrors 区块同样早有该 URL，无需重复插入。
- 教训：占位条目要先上线再计入统计，否则口径虚高；这次是补上了真实内容，不是新增条目。

### 33.5 口径更新

自控镜像 7 站 → **8 站**：GitHub Pages、Netlify、HF Space、Render、Cloudflare Pages、Neocities、Weebly、Vercel。8 × 25 = **200 条**；加 RTD 24 + GitBook 24 + dev.to 5 = **253 条 dofollow，30 个平台 / 27 个已上线**。

### 33.6 遗留

- Weebly 首页仍是瑜伽模板（"My Site" / PRACTICE / YOGA），浏览器输入连续三次被系统收回，未改成正式首页；25 条 dofollow 在 `/open-data.html` 上，不受影响。
- Vercel 项目用的是 `dist/hf-space` 版本（18,877 B，内嵌 CSV 浏览），与其余六站的 19,049 B 版本内容等价但体积不同，属正常差异。
"""

doc = open(PATH, encoding="utf-8").read()
assert ANCHOR in doc, "anchor missing"
assert "第三十三章" not in doc, "chapter already appended"
before = len(doc.encode("utf-8"))
doc = doc.rstrip() + CH + "\n"
open(PATH, "w", encoding="utf-8", newline="\n").write(doc)
after = len(doc.encode("utf-8"))
print("ledger", before, "->", after, "bytes")
