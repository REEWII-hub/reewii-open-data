# -*- coding: utf-8 -*-
"""把带两个决策页的 HF 卡片推到 huggingface（走 7890 代理）"""
import io, os, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
CARD = os.path.join(ROOT, r"hf\reewii-open-data\README.md")
REPO = "reewii/reewii-open-data"

os.environ.setdefault("HTTP_PROXY", "http://127.0.0.1:7890")
os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7890")

s = io.open(CARD, encoding="utf-8").read()
print("card chars:", len(s),
      "| apt:", s.count("apartment-furniture-clearance-chart"),
      "| ada:", s.count("ada-vs-design-guideline-clearance"))

if "--apply" in sys.argv:
    from huggingface_hub import HfApi
    tok = io.open(os.path.join(ROOT, ".hf_token"), encoding="utf-8-sig").read().strip()
    api = HfApi(token=tok)
    print("HF user:", api.whoami().get("name"))
    out = api.upload_file(path_or_fileobj=CARD, path_in_repo="README.md",
                          repo_id=REPO, repo_type="dataset",
                          commit_message="docs: add two decision pages (clearance chart, ADA vs guideline)")
    print("commit:", getattr(out, "commit_url", out))
