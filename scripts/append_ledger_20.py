# -*- coding: utf-8 -*-
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

BLOCK = '''

---

## 二十二、2026-12-18 增量（Vercel 上线 / 镜像内链 / dev.to 第三篇 / Crunchbase 阻塞）

### 22.1 Vercel 镜像站（已完成并验收）

- 部署方式：REST API inline 上传 `dist/hf-space`（28 文件），脚本 `reewii-open-data\\scripts\\vercel_deploy.py`。
- project `prj_zvuFbrTluYaavDoTGc7LPhi8HMau`；deployment `dpl_DWKgKokjWickRJ9kXtiFUaZ3jt9R`，READY。
- 公开域：`https://reewii-open-data-explorer.vercel.app`（19,049 B，title 正常）。
- **坑**：带 team 后缀的 `https://reewii-open-data-explorer-reewii.vercel.app` 返回 Vercel 登录页（614 KB），**不可对外引用**。
- 出链实测：`anchors->reewii.com 25 / dofollow 25 / nofollow 0 / unique 25`。
- sameAs：14 → 15 → **16**（Shopify 片段有 ~25 秒缓存，首次核验会看不到新值）。
- IndexNow：`scripts\\indexnow_submit_any.py reewii-open-data-explorer.vercel.app`，api.indexnow.org 与 www.bing.com/indexnow 均 202。
- token 存 `reewii-open-data\\.vercel_token`（名称 reewii-deploy，2027-12-18 到期）。

### 22.2 站内镜像互换链接（GSC 入链发现的关键一步）

问题：101 条 dofollow 大多落在镜像域，但 GSC「链接」只认 4 条，说明 Google 还没爬到镜像域。

动作：在 `reewii.com/pages/open-data`（page id `173418971430`）的 `ul.rw-d-mirrorlist` 里补两条镜像 <a href>，原区块已有 Zenodo / Kaggle / HF datasets / GitHub。

- 新增：`https://reewii-hub.github.io/reewii-open-data/`、`https://huggingface.co/spaces/reewii/reewii-open-data-explorer`。
- 写入：`PUT pages/173418971430.json`，`updated_at 2026-12-17T19:45:56-08:00`，body 49,316 → 49,800 B。
- 线上核验（等待 20 秒缓存后）：github.io / netlify / vercel / HF space / github repo / kaggle **全部命中**。
- 脚本：`scripts\\shopify_page_add_mirror_links.py`（幂等，含 marker 检查）。
- 意义：Google 抓 `/pages/open-data` 即发现 4 个镜像域，镜像站上 100 条 dofollow 才有机会进入 GSC 报告。

### 22.3 dev.to 第三篇（已上线）

- `https://dev.to/reewii_open_data/the-four-measurements-that-decide-whether-furniture-actually-fits-24mo`（id 5298970）
- 主题：门洞/对角线/楼梯平台/使用余量四条实测尺寸；纯美式英语、无价格、CC BY 4.0 口径。
- 出链实测：`reewii.com 7 条 dofollow / 6 个唯一目标`（doorway-stair-clearance、sofa-sizes、dining-chair-pullout、kitchen-island-aisle-width、desk-chair-clearance、open-data）。
- 发布脚本：`scripts\\devto_publish.py <md>`（解析 front matter，POST /api/articles）。**必须带 User-Agent 与 Accept: application/vnd.forem.api-v1+json，否则 403 空响应**。

### 22.4 Crunchbase 公司档案（阻塞，待平台接口恢复）

工单 #2855262（Frank, Dec 17 14:38 PST）明确：不代办建档，需自助 —— 注册账号 → 社媒认证 → `Resources` → `Create Profile`。

实操现状：
- 已登录（`wii` / `reewiin@gmail.com`），Cloudflare 已通过，`crunchbase.com/add-new` → `Create new Company profile` 可进入编辑页。
- 旧草稿 `8b175f75-7103-4903-a07d-ccf6f534ffd8` 因刷新丢失内容；新草稿 `fe9dd759-56eb-4409-b061-df1052bb54e0`。
- **Description 硬限制 2–140 字符**（180 字符会被拒）。已定稿：`Open, sourced furniture dimension data for US homes. 24 CC BY 4.0 datasets covering mattresses, sofas, tables and room clearances.`
- 待填值：Name `ReeWii`；Also Known As `TREELEN`；Legal Name `TREELEN INTERNATIONAL LIMITED`；Website `https://reewii.com`；Contact Email `sale@reewii.com`；HQ `33 Mong Kok Road / Mong Kok / Kowloon / Hong Kong`。
- **阻塞点**：地域与行业 autocomplete（Also Industries / City 输入框）一律返回 `No results matching` + snackbar `Oops. Something went wrong. Please try again later.`（试过 Hong Kong / New York / Furniture / E-Commerce，刷新后仍复现）。缺 City/Industries 时 `Save All Edits` 报 `There are errors in the edits you are trying to submit`。
- 结论：**非操作问题，是 Crunchbase 侧搜索接口在当前出口 IP 上不可用**。待接口恢复后重试；届时按 22.4 的待填值一次填完。
- 用户口径：不做人机验证。

### 22.5 下一步候选（按权重）

1. Crunchbase 建档（接口恢复即重试，属"已建档未完成"）。
2. Zenodo 原记录追加 creator = `Tiepeng Liu` + ORCID `0009-0004-3133-1723`（OpenAIRE 邮件建议，可让数据集挂上 ORCID；需 Zenodo token，台账暂无）。
3. ORCID 验证（`reewiin@gmail.com` 收不到验证信，与 Harvard Dataverse 同一投递问题）。
4. 新镜像/托管域：Cloudflare Pages、Render、Deno Deploy、Neocities（每个可复制 25 条 dofollow）。
5. Wikidata（排期 12/22，hCaptcha 需人工）。
'''

with io.open(LEDGER, 'a', encoding='utf-8') as f:
    f.write(BLOCK)
print('appended', len(BLOCK), 'chars')
