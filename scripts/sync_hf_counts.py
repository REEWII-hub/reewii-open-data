# -*- coding: utf-8 -*-
"""HF 数据集卡与 Space 首页同步到 25 表 / 287 行 / 438 列 / v2.4.0。

- dataset card ← hf/live-README.md
- Space 首页 ← dist/hf-space/index.html + README.md
必须走代理（HF 直连 10060）。
"""
import os

os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"

from huggingface_hub import HfApi  # noqa: E402

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOKEN = open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip()
api = HfApi(token=TOKEN)

CARD = os.path.join(ROOT, "hf", "live-README.md")
i1 = api.upload_file(path_or_fileobj=CARD, path_in_repo="README.md",
                     repo_id="reewii/reewii-open-data", repo_type="dataset",
                     commit_message="card: counts to 25 tables / 287 rows / 438 columns (v2.4.0)")
print("dataset card:", getattr(i1, "commit_url", i1))

for f in ("index.html", "README.md"):
    p = os.path.join(ROOT, "dist", "hf-space", f)
    if not os.path.exists(p):
        print("skip missing", f)
        continue
    i = api.upload_file(path_or_fileobj=p, path_in_repo=f,
                        repo_id="reewii/reewii-open-data-explorer", repo_type="space",
                        commit_message="counts: 25 tables / 287 rows / 438 columns (v2.4.0)")
    print("space", f, ":", getattr(i, "commit_url", i))
