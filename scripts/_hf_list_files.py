# -*- coding: utf-8 -*-
"""检查 HF 数据集仓库文件清单与卡片 frontmatter。"""
import os

os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
from huggingface_hub import HfApi  # noqa: E402

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
api = HfApi(token=open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip())
files = api.list_repo_files("reewii/reewii-open-data", repo_type="dataset")
data = sorted(f for f in files if f.startswith("data/"))
print("data files:", len(data))
print("has lighting-placement:", "data/lighting-placement.csv" in data)
missing = [d for d in data]
print([d for d in data])
