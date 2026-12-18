# -*- coding: utf-8 -*-
import io

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
add = """

## 十九、dofollow 审计：哪些外链真的传权（2026-12-17 实测）

用 `scripts/check_outbound_rel.py`、`scripts/check_rel_sites.py` 抓每个页面的 `<a>` 标签，看指向 reewii.com 的链接有没有 `rel="nofollow"`。

| 资产 | 页面大小 | reewii.com dofollow | nofollow | 结论 |
| --- | --- | --- | --- | --- |
| Netlify 镜像 | 19,049 B | **25** | 0 | 真传权，自控 HTML |
| GitHub Pages 镜像 | 19,049 B | **25** | 0 | 真传权，自控 HTML |
| HF static Space | 19,150 B | **25** | 0 | 真传权，自控 HTML |
| HF dataset 页 | 559,912 B | 0 | 25 | 全 nofollow，只做实体背书 |
| GitHub 仓库页 | 387,293 B | 0 | 29 | 全 nofollow |
| dev.to 个人页 | 62,671 B | 1 | 0 | 只有 profile 那条（`rel="noopener me ugc"`） |
| Hashnode 文章 | 50,313 B | 0 | 1 | 正文 nofollow |
| Telegraph 三篇 | 10,132 B | 0 | 2 | 全 nofollow |
| Kaggle / PyPI | JS 渲染 | 0 | 0 | 无静态锚点 |

**关键改版**：原镜像页只有 1 条站链（页脚），53 处只是字符串出现。改成在页面底部加「All 24 tables and their field dictionaries」静态列表，每张表一个 dofollow `<a>` 指向它在 reewii.com 的字段字典页（`/pages/furniture-clearance-dimensions`、`/pages/mattress-sizes` 等 24 个不同落地页），出链从 1 条涨到 25 条，三个镜像站合计 **75 条 dofollow，分布到 24 个不同 URL**。改的是 `scripts/build_hf_space.py`（新增 `__TABLE_LINKS__` 区块 + `.alltables` 样式），重建后分别部署：Netlify `netlify_redeploy.py`、GitHub `gh_update_docs.py`（commit `20f52d4d`）、HF `upload_hf_space.py`（commit `7b5d054`）。

同源镜像已提交 IndexNow：Netlify 与 GitHub Pages 均 202。

## 二十、Telegraph（已完成，仅流量价值）

`api.telegra.ph` 无需账号，`createAccount` + `createPage` 两步 API 直接发页，脚本 `scripts/telegraph_publish.py`，token 存 `.telegraph_token`。

三篇已上线：

- https://telegra.ph/US-Furniture-Clearance-Cheat-Sheet-The-Numbers-Behind-a-Room-That-Works-12-17
- https://telegra.ph/Mattress-Sizes-and-the-Room-Each-One-Actually-Needs-12-17
- https://telegra.ph/Kitchen-Island-Aisle-Widths-What-Actually-Fits

**实测出链带 `rel="nofollow"`**，不传权，只当低成本内容分发和抓取入口。

## 二十一、下一批候选平台（按 可执行 × dofollow × DA 排序）

| 平台 | 类型 | 出链 | 门槛 / 卡点 |
| --- | --- | --- | --- |
| Blogger (blogspot.com) | 博客 | dofollow | DA 100，只需 Google 账号；**卡在 Google 重新验证密码**，已到「验证身份」页 |
| Neocities | 静态托管 | dofollow | DA 90，邮箱注册；可整站复制镜像页（25 条） |
| Substack | 博客 | dofollow | DA 92，邮箱验证码 |
| Weebly | 建站 | dofollow | DA 93，邮箱注册 + 可能有验证码 |
| Strikingly | 建站 | dofollow | DA 80+，邮箱注册 |
| Carrd | 单页 | dofollow | DA 79，免费 3 站 |
| Cloudflare Pages | 静态托管 | dofollow | 需 CF 账号，可能 CF 验证；可整站复制 |
| Render / Deno Deploy | 静态托管 | dofollow | GitHub OAuth，无验证码，可整站复制 |
| Surge.sh | 静态托管 | dofollow | CLI 已装（v0.59.0），但**无 TTY 无法登录**，需 SURGE_TOKEN |
| Write.as / Bear Blog | 博客 | dofollow | 邮箱注册，门槛低 |

镜像类（Neocities / Cloudflare Pages / Render / Surge）性价比最高：同一套 `dist/hf-space` 直接推，一次拿 25 条 dofollow。博客类（Blogger / Substack）只有单页链接但宿主 DA 更高，适合做「实体提及」。
"""

with io.open(P, "r", encoding="utf-8") as f:
    cur = f.read()
if "十九、dofollow 审计" in cur:
    print("already appended")
else:
    with io.open(P, "a", encoding="utf-8", newline="\n") as f:
        f.write(add)
    print("appended", len(add))
