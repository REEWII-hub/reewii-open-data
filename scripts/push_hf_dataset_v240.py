import os
from huggingface_hub import HfApi

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
TOKEN = open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip()
api = HfApi(token=TOKEN)
info = api.upload_folder(
    folder_path=os.path.join(ROOT, "dist", "huggingface"),
    repo_id="reewii/reewii-open-data",
    repo_type="dataset",
    commit_message="v2.4.0: 25 tables / 287 rows, add lighting placement table",
)
print("commit:", getattr(info, "commit_url", info))
print("dataset: https://huggingface.co/datasets/reewii/reewii-open-data")
