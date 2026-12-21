# -*- coding: utf-8 -*-
"""把 hf/live-README.md 推成 HF 数据集卡的 README.md（去 Dataverse 旧 DOI 后同步）。"""
import os
from huggingface_hub import HfApi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip()
api = HfApi(token=TOKEN)
src = os.path.join(ROOT, "hf", "live-README.md")
info = api.upload_file(
    path_or_fileobj=src,
    path_in_repo="README.md",
    repo_id="reewii/reewii-open-data",
    repo_type="dataset",
    commit_message="card: Harvard Dataverse copy withdrawn (content type not supported) - cite Zenodo",
)
print("commit:", getattr(info, "commit_url", info))
