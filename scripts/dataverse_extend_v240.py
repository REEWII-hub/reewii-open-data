# -*- coding: utf-8 -*-
"""把 Harvard Dataverse 副本从 24 表/275 行 追平到 v2.4.0 的 25 表/287 行。

现状核对（2026-12-21 实测）：doi:10.7910/DVN/QESCI5 最新版本 1.0，25 个文件 =
24 个 .tab + README.md，缺的恰好是 lighting-placement（12 行），所以 24/275 与 25/287 的差正好是这张表。

用法:
  python scripts\\dataverse_extend_v240.py check            # 校验 token 与当前状态（不需要改动）
  python scripts\\dataverse_extend_v240.py apply            # 加表 + 换 README + 发布 minor 版本
  python scripts\\dataverse_extend_v240.py apply --no-publish
Token: 默认读环境变量 DATAVERSE_TOKEN，或用 --token 传入。
"""
import argparse, io, json, os, sys, time
import requests

BASE = "https://dataverse.harvard.edu"
PID = "doi:10.7910/DVN/QESCI5"
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
DATA = os.path.join(ROOT, "dist", "huggingface", "data")
NEW_TABLE = "lighting-placement.csv"
README = os.path.join(ROOT, "dist", "huggingface", "README.md")

S = requests.Session()
S.headers.update({"User-Agent": "reewii-dataverse-sync/1.0"})


def die(msg):
    print("FAIL:", msg)
    sys.exit(1)


def check_token(tok):
    r = S.get(BASE + "/api/users/:me", headers={"X-Dataverse-key": tok}, timeout=60)
    if r.status_code != 200:
        die("token 无效 %s %s" % (r.status_code, r.text[:300]))
    j = r.json()["data"]
    print("token OK ->", j.get("identifier"), "|", j.get("displayName"), "| superuser:", j.get("superuser"))
    return j


def dataset():
    r = S.get(BASE + "/api/datasets/:persistentId/", params={"persistentId": PID}, timeout=60)
    if r.status_code != 200:
        die("读数据集失败 %s %s" % (r.status_code, r.text[:300]))
    v = r.json()["data"]["latestVersion"]
    files = {f["dataFile"]["filename"]: f["dataFile"]["id"] for f in v["files"]}
    print("dataset version %s.%s | files %d | released %s"
          % (v["versionNumber"], v["versionMinorNumber"], len(v["files"]), v.get("releaseTime")))
    print("  has %s : %s" % (NEW_TABLE, NEW_TABLE in files))
    print("  has lighting-placement.tab : %s" % ("lighting-placement.tab" in files))
    return v, files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "apply"])
    ap.add_argument("--token", default=os.environ.get("DATAVERSE_TOKEN", ""))
    ap.add_argument("--no-publish", action="store_true")
    a = ap.parse_args()
    if not a.token:
        die("缺 token：设置环境变量 DATAVERSE_TOKEN 或传 --token")

    check_token(a.token)
    v, files = dataset()

    src = os.path.join(DATA, NEW_TABLE)
    if not os.path.exists(src):
        die("本地缺 %s" % src)
    n_rows = sum(1 for _ in io.open(src, encoding="utf-8")) - 1
    print("local %s rows=%d" % (NEW_TABLE, n_rows))
    if n_rows != 12:
        die("lighting-placement 应为 12 行，实读 %d 行，先核对 CSV" % n_rows)

    if a.mode == "check":
        print("\ncheck 通过，未做任何写入。")
        return

    hdr = {"X-Dataverse-key": a.token}
    # 1) 加表（.tab 口径与既有文件一致，Dataverse 会自行转存）
    if NEW_TABLE in files or "lighting-placement.tab" in files:
        print("已存在 lighting-placement，跳过上传")
    else:
        meta = {"originalFileName": "lighting-placement.tab", "path": "", "directoryLabel": "data",
                "description": "Lighting placement: fixture height and spacing over counters, tables, sconces and walls (12 rows, 16 columns). Added for v2.4.0.",
                "categories": ["Data"], "restrict": "false"}
        with open(src, "rb") as fh:
            r = S.post(BASE + "/api/datasets/:persistentId/add",
                       params={"persistentId": PID}, headers=hdr,
                       data={"jsonData": json.dumps({"files": [meta]})},
                       files={"file": ("lighting-placement.tab", fh, "text/tab-separated-values")}, timeout=180)
        print("add ->", r.status_code)
        if r.status_code != 200:
            die("加表失败 %s" % r.text[:500])

    # 2) 替换 README.md（把 24 表/275 行口径改成 25 表/287 行）
    v, files = dataset()
    rid = files.get("README.md")
    if rid and os.path.exists(README):
        with open(README, "rb") as fh:
            r = S.post(BASE + "/api/files/%d/replace" % rid, headers=hdr,
                       files={"file": ("README.md", fh, "text/markdown")}, timeout=180)
        print("replace README ->", r.status_code)
        if r.status_code != 200:
            die("README 替换失败 %s" % r.text[:500])
    else:
        print("README 跳过（远程无此文件或本地缺）")

    # 3) 发布 minor 版本
    if a.no_publish:
        print("按 --no-publish 停在草稿；到网页点 Publish 或重跑 apply。")
        return
    time.sleep(1)
    r = S.post(BASE + "/api/datasets/:persistentId/actions/:publish",
               params={"persistentId": PID, "type": "minor"}, headers=hdr, timeout=180)
    print("publish(minor) ->", r.status_code, r.text[:200])
    if r.status_code != 200:
        die("发布失败，先看草稿状态再重试")
    dataset()


if __name__ == "__main__":
    main()
