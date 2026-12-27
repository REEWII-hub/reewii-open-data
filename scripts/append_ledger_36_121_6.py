# -*- coding: utf-8 -*-
"""追加台账 §36.121.6：RTD 与 Render 已修，Kaggle 仍卡账号。"""
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

### 36.121.6 当日追平：RTD 与 Render 已清，只剩 Kaggle（2026-12-25 晚）
首跑两个 FAIL 后来都靠「先找对入口」解决了，说明之前判成「要账号」判早了一步：
- **readthedocs**：RTD 后台其实已登录（`app.readthedocs.org` 打开是项目页，不是登录页）。构建列表每行有 `Rebuild version`，点 latest 那行的重建 → 新构建 `#36943442`（commit `8fdd33ea`）。构建完成后前台已变成 **25 CSV tables, 287 rows, 438 columns** + `10.5281/zenodo.25448057`。**结论：RTD 不是 webhook 问题，是 Webhook 只在有 push 时触发、而它上一次构建是手动触发的旧 commit；需要时手动 Rebuild 即可。**
- **render**：不是「没 deploy hook」。仓库里有 `render-site/` 目录（里面有独立的 index.html / llms.txt / sitemap.xml / data/ 25 个 CSV），Render 静态站就是从这个目录发布的，push 到 main 自动重建。之前一直没更新是因为**每轮只改 `docs/`，没人改 `render-site/`**。`scripts/_rebuild_render_site.py` 以 `docs/index.html` 为源重建 `render-site/`（canonical 换 onrender 域名、同步 25 个 CSV、llms.txt 换域名），commit `5d4faa0` 推送后约 2 分钟线上变 25 tables / 287 rows / 0 旧值。**教训：同一个页面有多个发布目录（docs/、render-site/、dist/mirrors/*、hf/），改一处不等于改全站；§36.119.5 的发版清单里只写了 `render-site/` 却没写「它和 docs 是两份独立文件」。**
- **kaggle**：确认无解。数据集页的「More options for this dataset」只有 New notebook / Add to Collection / Bookmark / Social share / Report issue，**没有 Edit dataset** —— `reewii` 账号对这个数据集没有编辑权，API 的 403 不是权限范围问题是账号归属问题。要么给 REEWIIshop 的 API token，要么用该账号登录后台改。

复跑结果：站内 28/28 PASS，站外 **9/10 PASS**（ghpages / netlify / vercel / cfpages / neocities / render / hf-dataset-card / hf-space / readthedocs），唯一 FAIL 是 kaggle。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT)
print("appended", len(TEXT))
