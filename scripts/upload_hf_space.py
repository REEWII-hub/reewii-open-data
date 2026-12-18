import os
from huggingface_hub import HfApi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip()
REPO = "reewii/reewii-open-data-explorer"

api = HfApi(token=TOKEN)
info = api.upload_folder(
    folder_path=os.path.join(ROOT, "dist", "hf-space"),
    repo_id=REPO,
    repo_type="space",
    commit_message="Initial explorer: 24 tables, 275 rows, source tiers on every row",
)
print("commit:", getattr(info, "commit_url", info))
print("space:  https://huggingface.co/spaces/" + REPO)
