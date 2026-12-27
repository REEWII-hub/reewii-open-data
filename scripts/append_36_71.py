# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.71 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.71 Zenodo 25290889 描述补 supersedes 一句（顺带打通 InvenioRDM 的元数据编辑通道）

**一、目标与结果。** 25290889（v2.2.0，24 表 275 行）自己的描述里既没反指 25243604，也没写 concept DOI，导致它被检索到时无法自证「我是最新的」。已在其描述**开头**插入一段：

> This record is v2.2.0 and supersedes 10.5281/zenodo.25243604 (v2.0.0, 16 tables, 170 rows), which must not be cited. The concept DOI 10.5281/zenodo.25243603 always resolves to the newest release; the version DOI for this data is 10.5281/zenodo.25290889. Superseded snapshot on figshare: 10.6084/m9.figshare.35336998.

描述 3,693 → 4,141 字符。公开 API 复核：`version` 仍是 2.2.0、`doi` 仍是 25290889、`conceptdoi` 25243603 不变、versions 列表仍只有 `(25290889, 2.2.0)` 与 `(25243604, 2.0.0)` 两条 —— **没有产生新版本**，`creators`/`rights`(cc-by-4.0)/`related_identifiers` 原样保留，文件仍是 1 个 zip。

**二、Token。** 之前一直缺 `ZENODO_TOKEN`，本轮在网页 UI 现建了一个：`/account/settings/applications/tokens/new/` → 名称 `reewii-api-2026-12-20` → 勾 `deposit:actions` + `deposit:write` → Create → 详情页 `/account/settings/applications/tokens/569514/` 会一次性展示 60 字符 token。已落盘到 `.zenodo_token` 并加入 `.gitignore`（**记住：这个 token 只显示一次**）。

**三、真正踩的坑（这段是重点，以前每次都会撞）。**

1. `PUT /api/deposit/depositions/{id}`（legacy）对**已发布**记录返回 **404**，不能用来改元数据。
2. `DELETE /api/records/{id}/draft` 返回 204，可安全丢弃无效 draft；`POST /api/records/{id}/draft` 返回 **201**，是 InvenioRDM 的「编辑已发布记录」入口（同 id，不新建版本）。
3. **关键：draft 的 GET 返回的是 legacy 形状**（`access_right` / `relations` / `relation` / `resource_type.type`），但**publish 时按 RDM schema 校验**。用 legacy 形状 PUT 会 200 成功、publish 却报 400：`metadata.resource_type / metadata.creators / related_identifiers.N.relation_type Missing data for required field`。必须在 PUT 时就把 metadata 写成 RDM 形状：
   - `creators`: `[{"person_or_org": {"type": "organizational", "name": "ReeWii"}, "affiliations": [{"name": "ReeWii, reewii.com"}]}]`
   - `resource_type`: `{"id": "dataset"}`
   - `rights`: `[{"id": "cc-by-4.0"}]`（不是 `license`）
   - `related_identifiers`: `[{"identifier": …, "scheme": "url", "relation_type": {"id": "issupplementto"}, "resource_type": {"id": "publication-other"}}]`
   - **`publisher` 必须给 `"Zenodo"`**，否则最后一步报 `Missing publisher field required for DOI registration.`
4. `PATCH /api/records/{id}/draft` 返回 **405**，只能用 `PUT`。
5. `zenodo.org` 在本机 **DNS 经常解析失败**（`getaddrinfo failed`，`www.zenodo.org` 又能解析），一律走 `HTTP_PROXY=http://127.0.0.1:7890`。
6. 流程顺序：`POST draft` → `PUT draft`（RDM 形状）→ `POST /draft/actions/publish`（202）。发布后 state=`published`、modified 时间更新。

**四、脚本**：`scripts\zenodo_fetch_record.py`、`zenodo_make_draft.py`、`zenodo_draft_patch_publish.py`、`zenodo_rebuild_draft.py`、`zenodo_discard_draft.py`、`zenodo_rdm_publish.py`（最终可用版）、`zenodo_verify_patch.py`、`zenodo_probe_endpoints.py`、`diag_zenodo_net.py`、`save_zenodo_token.py`。

**五、踩过的废案**（不要再试）：legacy deposit PUT、用 draft GET 回来的 metadata 原样 PUT 回去、`PUT` 只传 `{"metadata": {...}}` 而不补 RDM 字段。

**六、Copilot 的一个反直觉发现。** 本机系统代理**本来就是开的**：`HKCU\...\Internet Settings` 里 `ProxyEnable=1`、`ProxyServer=127.0.0.1:7890`，而 7890 出口实测就是 `23.247.137.192 / San Jose US`；Chrome 启动参数里没有任何 `--proxy-server` 或 `--no-proxy-server`，即 Chrome 应当已在走美国出口。在这种前提下 Copilot 仍然回「你所在的区域不支持 Copilot」。**这意味着封锁大概率不是出口 IP，而是账号/地区策略**（或 Clash 的规则把 `copilot.com` 走了直连，需在 Chrome 里打开 `ipinfo.io/json` 才能定论）。结论未定，不写死。
"""

s = s.rstrip("\n") + "\n\n" + BLOCK + "\n"
io.open(P, "w", encoding="utf-8").write(s)
print("appended, len now", len(s))
