# -*- coding: utf-8 -*-
import io, os

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
add = """

## 十六、Netlify 镜像站 + IndexNow（2026-12-17，已完成）

账号 `Tiepeng Liu / reewiin@gmail.com`，team `reewii-hub`，Hobby 计划，GitHub OAuth 注册（全程无验证码）。问卷三步的 radiobutton 用 `performSecondaryAction(index,'invoke')` 才能选中，Next 需点两次。

- PAT：`reewii-deploy`，180 天（2027-03-17 到期），scope `reewii` / All Projects，存 `.netlify_token`
- 部署：`POST /api/v1/sites` 建站 + `POST /sites/{id}/deploys` 传 zip，脚本 `scripts/netlify_deploy.py`、`scripts/netlify_redeploy.py`
- 站点：https://reewii-open-data-explorer.netlify.app （site id `cf5d2370-cb88-485e-8b56-a1afb5c48dc9`）
- 验证：首页 200 / 14,638 bytes / 53 处 reewii.com / 1 段 JSON-LD / 24 个 CSV 与 robots.txt 均可直取

两个坑：

1. 新账号建站默认 `sso_login=true`、`sso_login_context=all`，站点对公网直接 401。PATCH `{"sso_login": false}` 解除；`sso_login_context` 只接受白名单值，填 `some` 会 422。
2. `snippets/rw-org-sameas.liquid` 的规则是 URL 至少 4 段且末段非空，`https://reewii-open-data-explorer.netlify.app` 只有 3 段被静默丢弃，所以主题改了但线上不显示。已放宽该片段：`.netlify.app` / `.vercel.app` / `.github.io` / `.pages.dev` / `.web.app` / `.onrender.com` 的根域直接放行（备份 `dist/shopify-backup/rw-org-sameas.liquid.bak`）。

结果：Organization.sameAs 升到 **15 条**，线上 `/pages/open-data` 实测命中 netlify 域。

IndexNow（无需账号，直接 API）：

- key `d4b1bcc7dd97cab1e7df37a983230f51`，已放 Netlify 站点根（`/{key}.txt`）与 GitHub Pages `docs/{key}.txt`（commit `5832f99`）
- 提交 `api.indexnow.org` 均 202，Bing 端 200
- 脚本 `scripts/indexnow_submit.py`、`scripts/indexnow_submit_host.py`；GitHub Pages 的 keyLocation 必须带 `/reewii-open-data/` 前缀，否则 404

## 十七、Vercel（账号已建，部署阻塞）

账号 `Tiepeng Liu / reewiin@gmail.com`，Hobby 计划，team slug `reewii`，GitHub OAuth 注册（无验证码）。Scope 选 Hobby 避开了 Pro 试用绑卡。

阻塞点：Tokens 页点 `Create Token` 后触发邮箱验证，用户给的 `568250` 被判无效/过期；随后 Chrome 主窗口被关掉，只剩一个无痕窗口（Crunchbase magic-login），PIP SDK 报 Win32 1455（提交内存不足）与 IPC 错误，无法继续输入。

恢复步骤（已和用户对齐）：用户在常用 Chrome 打开 `https://vercel.com/account/settings/tokens` → 回一句「好了」→ 给最新一封验证码 → 我填码、生成 180 天 token、用 `/v13/deployments` 部署 `dist/hf-space`、把 `*.vercel.app` 追加进 sameAs。

## 十八、其他渠道现状（2026-12-17 复核）

| 渠道 | 状态 |
| --- | --- |
| A4 ORCID | iD `0009-0004-3133-1723` 已建，`reewiin@gmail.com` 收不到验证信，编辑锁死；Websites/Works 4 个 DOI/Employment 三项未做 |
| A1 OpenAIRE | API 查 `total=0`，已发 helpdesk 申请收录邮件 |
| A2 CORE | 搜索页 403，无自助入口，跳过 |
| B1 GitLab / B2 SourceForge / C1 HackerNoon / D1 OpenCorporates | 均需账号，GitLab 卡 Arkose，其余未启动 |
| B3 HF Space | 已完成，直链 `https://reewii-reewii-open-data-explorer.static.hf.space/index.html` |
| Crunchbase | 网页建档被 Cloudflare 封，已发工单 `#2855262`，等 1-3 工作日 |
| Wikidata | hCaptcha + NCORP 需 2 条独立媒体，排期 12/22 PH 上线后 |
| LinkedIn 公司页 | 用户决定先不验证，未建 |
| Product Hunt | 已排期 2026-12-22 12:01 AM PST |
| npm | 未登录、无凭据，发布需切官方源 + 邮箱 OTP |
"""

with io.open(P, "r", encoding="utf-8") as f:
    cur = f.read()
if "十六、Netlify 镜像站" in cur:
    print("already appended")
else:
    with io.open(P, "a", encoding="utf-8", newline="\n") as f:
        f.write(add)
    print("appended", len(add), "chars")
print("total lines:", cur.count("\n") + add.count("\n"))
