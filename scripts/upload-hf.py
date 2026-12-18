#!/usr/bin/env python
"""Publish the ReeWii open-data tables to Hugging Face Datasets.

Usage:
    python upload-hf.py --token hf_xxxxxxxx

Creates (or reuses) the dataset repo, uploads the whole folder, and prints
the public URL. Safe to re-run: existing files are overwritten in place and
the dataset keeps a single commit history.
"""
import argparse
import sys
from pathlib import Path

from huggingface_hub import HfApi

REPO_NAME = "open-data"
LOCAL_DIR = Path(__file__).resolve().parent / "reewii-open-data"
IGNORE = ["*.zip", "__pycache__/*", ".venv*/*", "dist/*"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--token", required=True, help="Hugging Face write token")
    ap.add_argument("--org", default=None, help="Publish under this org instead of your user")
    ap.add_argument("--private", action="store_true", help="Create as private (not recommended)")
    args = ap.parse_args()

    if not LOCAL_DIR.is_dir():
        print("FAIL: local folder missing:", LOCAL_DIR)
        return 1

    api = HfApi(token=args.token)

    try:
        who = api.whoami()
    except Exception as exc:  # noqa: BLE001
        print("FAIL: token rejected ->", exc)
        return 2

    user = who.get("name")
    orgs = [o.get("name") for o in who.get("orgs", [])]
    if args.org:
        namespace = args.org
    elif "reewii" in orgs:
        namespace = "reewii"
    else:
        namespace = user

    repo_id = f"{namespace}/{REPO_NAME}"
    print("account   :", user)
    print("orgs      :", ", ".join(orgs) if orgs else "(none)")
    print("repo      :", repo_id)

    api.create_repo(
        repo_id=repo_id,
        repo_type="dataset",
        exist_ok=True,
        private=args.private,
    )
    print("repo ready:", repo_id)

    api.upload_folder(
        folder_path=str(LOCAL_DIR),
        repo_id=repo_id,
        repo_type="dataset",
        ignore_patterns=IGNORE,
        commit_message="ReeWii Open Data v2.2.0 - 24 tables, 275 rows, CC BY 4.0",
    )

    url = f"https://huggingface.co/datasets/{repo_id}"
    print("DONE ->", url)
    print("raw   ->", f"{url}/resolve/main/data/sofa-seat-room.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
