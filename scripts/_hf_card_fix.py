# -*- coding: utf-8 -*-
"""HF 数据集卡补齐：25 个 config、version 2.4.0、正文计数改真值，然后上传。"""
import io
import os
import re
import sys

os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
P = os.path.join(ROOT, "hf", "live-README.md")
t = io.open(P, encoding="utf-8", newline="").read()
orig = t
log = []

# 1) 补 lighting-placement config（插在 configs 列表末尾，即分隔线前）
if "config_name: lighting-placement" not in t:
    anchor = "  - config_name: closet-aisle\n    data_files: data/closet-aisle.csv\n"
    if anchor in t:
        t = t.replace(anchor, anchor + "  - config_name: lighting-placement\n    data_files: data/lighting-placement.csv\n", 1)
        log.append("config+lighting-placement")
    else:
        log.append("ANCHOR-MISS")

# 2) frontmatter version
t, n = re.subn(r"(?m)^version:\s*2\.2\.0\s*$", "version: 2.4.0", t)
log.append("version=%d" % n)

# 3) 标题与首段计数
for pat, rep, tag in [
    (r"# ReeWii Open Data — 24 US furniture sizing and clearance datasets",
     "# ReeWii Open Data — 25 US furniture sizing and clearance datasets", "title"),
    (r"275 rows across 24 tables", "287 rows across 25 tables", "lead"),
    (r"\b24 tables\b", "25 tables", "tables"),
    (r"\b275 rows\b", "287 rows", "rows"),
    (r"\b422 columns\b", "438 columns", "cols"),
    (r"2\.2\.0", "2.4.0", "ver"),
    (r"10\.5281/zenodo\.25290889", "10.5281/zenodo.25448057", "doi"),
]:
    t, c = re.subn(pat, rep, t)
    if c:
        log.append("%s=%d" % (tag, c))

io.open(P, "w", encoding="utf-8", newline="").write(t)
print("changes:", ", ".join(log))
cfgs = len(re.findall(r"config_name:", t))
print("configs now:", cfgs)
left = [p for p in (r"24 tables", r"275 rows", r"422 columns", r"2\.2\.0", r"25290889") if re.search(p, t)]
print("residual patterns:", left)

if "--apply" in sys.argv:
    from huggingface_hub import HfApi
    api = HfApi(token=io.open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip())
    info = api.upload_file(path_or_fileobj=P, path_in_repo="README.md",
                           repo_id="reewii/reewii-open-data", repo_type="dataset",
                           commit_message="card: 25 tables / 287 rows / v2.4.0, add lighting-placement config")
    print("uploaded:", getattr(info, "commit_url", info))
else:
    print("dry-run (pass --apply)")
