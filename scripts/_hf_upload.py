import os, sys
from huggingface_hub import HfApi

REPO = sys.argv[1] if len(sys.argv) > 1 else "reewii/reewii-open-data"
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist", "huggingface")

api = HfApi(token=os.environ["HF_TOKEN"])
api.create_repo(repo_id=REPO, repo_type="dataset", exist_ok=True, private=False)
out = api.upload_folder(
    folder_path=SRC,
    repo_id=REPO,
    repo_type="dataset",
    commit_message="ReeWii open furniture sizing datasets v2.0.0 (16 CSVs, CC BY 4.0)",
)
print("commit:", out.commit_url, out.oid)
print("page:  https://huggingface.co/datasets/" + REPO)
