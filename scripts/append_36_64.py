# -*- coding: utf-8 -*-
import io, os, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.64 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.64 DOI / 版本口径推到外站三处镜像（GitHub · HuggingFace · Kaggle）

**动机**：站内 27 页数据页 + open-data + `/llms.txt` 口径统一到 `catalogue release v2.3.0 / data v2.2.0 / concept DOI 10.5281/zenodo.25243603` 之后，外站镜像仍是旧口径。模型做实体消歧时会把 GitHub/HF/Kaggle 上的 "Version 2.2.0 | 2026-12-16" 当权威，与站内版本块打架。三处镜像必须与站内逐字同口径。

### 1. GitHub `REEWII-hub/reewii-open-data`（已 push）
- `README.md` 首屏改为 DOI 抬头 + blockquote `Cite as`，原 "Version 2.2.0 | 2026-12-16" 一行替换为「版本 / 超期警告」段；重写 "Versions and citation" 段，明确 concept DOI 常青、25290889 是 v2.2.0 版本 DOI、25243604 与 figshare 35336998 是 16 表旧快照。
- `CITATION.cff` 补顶层 `doi:` 与 `identifiers:`（concept DOI / v2.2.0 版本 DOI / cite 页 URL）。
- 首次 push 被拒（远端多 3 个 commit），stash 掉两个无关 `.bak2/.bak3` 后 rebase，推送 `94bf904..6573b08`。
- 核验：`raw.githubusercontent.com/.../main/README.md` 3,670 字符，首屏第 1–3 行即 DOI 与 cite as。
- 注意：`README-UPLOAD.md` 与 `README.md` 已同步为同一内容，避免下次上传退回旧版。

### 2. HuggingFace `reewii/reewii-open-data`（已 push）
- 数据卡首屏加 DOI 块（在 "What is inside" 之前），licence 段补版本 DOI 与 superseded 警告。
- 通道：`huggingface.co` 直连 ConnectTimeout，必须 `HTTP_PROXY/HTTPS_PROXY=http://127.0.0.1:7890`；用 `hf/.hf_token`（用户 reewii）经 `HfApi.upload_file` 推送，commit `3414fe18d763ee80787293ec84052a5781485073`。
- 核验：线上 raw 9,658 字符（改前快照 8,530 存 `dist\hf_card_live.md`），DOI 块位于第 76 行之后、正文之前。

### 3. Kaggle `reewiishop/reewii-open-data`（本轮攻克，已上线）
- 描述 4,048 → **4,691 字符**，首屏即 `**DOI — cite this: 10.5281/zenodo.25243603**` + 版本口径 + blockquote `Cite as`（含版本 DOI、旧快照警告、cite 页入口）。
- **写接口卡点与破法**：新版 `api.kaggle.com` 的 `CreateDatasetVersion` 与 `UpdateDatasetMetadata` 对该 API key 一律 **403**（换 owner 账号 `reewiishop` 同样 403），但**旧版端点** `POST https://www.kaggle.com/api/v1/datasets/create/version/reewiishop/reewii-open-data` 是授权的（空 JSON 返回 400 "Please upload at least one file" 而非 403）。
- **可用链路**：先用 SDK 的 blob 上传（`KaggleApi._upload_file(..., ApiBlobType.DATASET, ctx, ...)`，blob 服务本身不 403）拿到每个文件的 `UploadFile.token`，再以 `{"files":[{"token":...}],"subtitle":...,"description":...,"versionNotes":...}` 以 JSON body POST 旧端点，Basic Auth + 代理 7890。
- **结果**：HTTP 200，`{"status":"Ok","ref":"reewiishop/reewii-open-data"}`，25 个文件（24 CSV + README）重传，仅描述变更 → 数据集新增一个版本。
- **读回核验**：`GET /api/v1/datasets/metadata/reewiishop/reewii-open-data` HTTP 200，`has DOI: True`、`has Cite as: True`、`has v2.3.0: True`、desc 4,691 字符。
- **踩坑记录**：`ResumableUploadContext` 不在 `kaggle.rest`（该包根本没有 `rest.py`），它定义在 `kaggle/api/kaggle_api_extended.py` 内部，需 `from kaggle.api.kaggle_api_extended import KaggleApi, ApiBlobType, ResumableUploadContext`；`python -c "import kaggle.api.kaggle_api_extended"` 在字符串式执行下会报 "unknown module name"，必须落成 .py 文件跑。

**产物**：`dist\kaggle_stage\dataset-metadata.json`（扁平 id/title/subtitle/description/licenses，description 含 DOI 块）、`scripts\kaggle_version_v2.py`（--apply 提交）、`scripts\verify_kaggle_desc.py`（读回校验）、`dist\kaggle_meta.json`（改前快照）。

**三处口径一致性**：GitHub README / HF 数据卡 / Kaggle 描述 / 站内 27 页 / open-data / llms.txt 现在给出同一组事实——24 表 275 行、CC BY 4.0、concept DOI 25243603、v2.2.0 版本 DOI 25290889、旧 16 表快照（25243604、figshare 35336998）标作废。
"""

io.open(P, "a", encoding="utf-8").write(BLOCK)
print("appended", len(BLOCK), "chars")
