# -*- coding: utf-8 -*-
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

SECTION = """

---

## 第二十六章 2026-12-18 第五轮增量（GitBook 镜像站落地）

### 26.1 平台选择

RTD（Read the Docs）之后再补一个高权文档平台。选 GitBook：gitbook.io 域权重高、页面可被索引、正文外链默认不加 rel（dofollow），且支持一次性导入 Markdown 批量建页。运营主体仍是 TREELEN INTERNATIONAL LIMITED，站点挂在组织 ReeWii 下。

### 26.2 建站路径（全部浏览器操作）

1. app.gitbook.com 登录页先用邮箱失败（地址栏未聚焦，URL 被打进邮箱框，报 "Please enter a valid email address"），改走 **Continue with GitHub**（账号 REEWII-hub）。
2. 关键坑：点 Continue with GitHub 后主窗口看似无反应，实际是在**独立新窗口**打开 GitHub OAuth 授权页（Authorize GitBook.com）；后续 App 安装也是新窗口。必须 listWindows 才能发现。
3. 建组织：Organization name = ReeWii，引导选 "I have content to import"，可见性默认 Public to the internet，Create my docs。
4. 产物：组织 `ReeWii`（org id `zft6cDO2Yt78rjCdirRB`）、站点 `ReeWii Docs`（site id `site_xTAiN`）。

### 26.3 Git Sync 走不通，改文件导入

- Git Sync 配置链路本身能走通（GitHub App「GitBook.com」可正常安装到 REEWII-hub，All repositories；仓库 reewii-open-data + main 能选中），但校验恒报 `.gitbook-docs.yml does not exist on this branch`，Sync 按钮永久 disabled。
- 已在本地补写 `.gitbook-docs.yml` / `gitbook-docs.yaml` / `gitbook/.gitbook.yaml` 并 push（commit `8e60695`），用 raw.githubusercontent.com 验证远端文件 200、272 字节存在，GitBook 仍报不存在，刷新与 Reconnect 均无效 → 判定为 GitBook App 侧读取/缓存问题，**Discard 掉 Git Sync**。
- 改走 **Files import**：`scripts/build_gitbook.py` 从 `mkdocs/*.md` 生成 `gitbook/`（24 数据页 + README + SUMMARY），打 `dist/reewii-gitbook.zip`（17,967 字节），站点 Overview → Add content → Files import → 文件对话框填 zip 绝对路径 → 导入。
- 注意：`datasets.json` 的 key 与 mkdocs 实际文件名不一致，按 datasets.json key 复制只成功 14 个，必须直接枚举 `mkdocs/*.md`。
- 导入产出 space **Imported content**（space id `D6bgL6L4Hui5yRIBqLcd`），编辑器里 24 页正文完好，字段表（rows/columns/license/DOI）与 "Full table on the ReeWii site: https://reewii.com/pages/..." 链接都在。
- 合并：Changes 页右上 "Ready to merge" → Merge status 面板 5/5 检查全绿 → Merge changes → 提示 "Change request merged"。

### 26.4 发布：section 必须 Undraft

只 Merge 还不够。站点根 section 是创建时自动生成的 `ReeWii Docs`（内容是一个空的默认 Page），导入内容在第二个 section 里且标着 **Draft**，所以线上 sitemap 只有 1 条 loc、内页全 404。

解法：Site structure → 选中 `Imported content` 节点 → 右侧面板改 Title 为 `Open Data`、Slug 改为 `open-data` → 点 **Undraft**（确认弹窗点 Confirm，提示「This section will be visible on your published site right away」）→ Save（提示 "Section updated"）。

### 26.5 线上核验（实测）

- 首页 `https://reewii.gitbook.io/reewii-docs/open-data` → 200
- 24 个数据页（根即 bookshelf-depth-sizes，另有 bar-stool-height、bathroom-vanity-clearance、bedroom-circulation、closet-aisle、closet-depth-sizes、coffee-table-sizes、crib-clearance、curtain-rod-length、desk-chair-clearance、dining-chair-pullout、dining-table-sizes、doorway-stair-clearance、dresser-clearance、furniture-clearance-dimensions、kitchen-island-aisle-width、laundry-clearance、mattress-sizes、nightstand-height、rug-sizes、sideboard-depth、sofa-sizes、tv-size-viewing-distance、wall-art-hanging-height）全部 **200**。
- 外链：24 页各 1 条指向 reewii.com 的锚点，`rel` 为空 = **dofollow**，合计 **24 条 dofollow**。
- 局限（待补）：每页第二处 "CSV download and the rest of the collection: https://reewii.com/pages/open-data" 在 GitBook 渲染为纯文本、未自动转成 `<a>`，所以是 1 条/页而不是 2 条/页。要变 2 条需逐页把该行改成 Markdown 链接，本轮未做。
- sitemap-pages.xml 当时仍只列站点根页 1 条（section 刚 undraft，索引未刷新）。

### 26.6 sameAs 追加

执行 `shopify_sameas_add_netlify.py "https://reewii.gitbook.io/reewii-docs/open-data"`，put 200，30 秒后线上 Organization `sameAs` 由 **22 条 → 23 条**，末条即 GitBook 路径（带真实路径，未触发 `rw-org-sameas.liquid` 的根域白名单过滤，无需再改白名单）。

### 26.7 踩坑记录（避免重复浪费）

- GitBook 页面**坐标点击大面积失效**：地址栏与弹层按钮坐标点击多次无反应（把 URL 打进邮箱框、Start Import 点两次无效）。可靠方式是 AX `click(idx)`；AX 索引每轮都变，每次 `getState({disableDiffing:true})` 重新定位。
- 站点 structure / 编辑器页面首次 getState 只返回浏览器框架、网页内容不在 AX 树里（树长仅 6,835 字符）。点一下页面内元素（例如结构树节点）后 AX 才完整展开。
- 弹层（Import Files / Git Sync / Undraft 确认）是 `window` 角色节点，需在树里单独定位。
- 环境常态：`Wait for explicit user resume` 需用户本机点确认；`App belongs to an earlier desktop binding` 需重新 listWindows + getApp({windowId})。
- `getState({screenshot:true})` 偶发 `GUI_CODING_IMAGE_UPLOAD_FAILED`（上传超时），不影响已执行动作，改用 disableDiffing 文本读继续。

### 26.8 本轮资产汇总

| 项目 | 地址 | 状态 |
| --- | --- | --- |
| GitBook 站点根 | https://reewii.gitbook.io/reewii-docs/ | 已发布（默认 section 仍为空 Page） |
| GitBook 数据镜像 | https://reewii.gitbook.io/reewii-docs/open-data | 200，24 页 dofollow |
| space id | D6bgL6L4Hui5yRIBqLcd | 24 页 + README |
| sameAs | 22 → 23 条 | 已核验 |
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as f:
    f.write(SECTION)

print("appended bytes:", len(SECTION.encode("utf-8")))
print("new size:", os.path.getsize(LEDGER))
