#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Deploy dist/hf-space to Vercel via REST API (inline files)."""
import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist", "hf-space")
TOKEN = open(os.path.join(ROOT, ".vercel_token"), encoding="utf-8").read().strip()

PROXY = "http://127.0.0.1:7890"
TEAM_SLUG = "reewii"
PROJECT = "reewii-open-data-explorer"

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
)
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
opener.add_handler(urllib.request.HTTPSHandler(context=ctx))


def call(method, url, payload=None):
    data = None
    headers = {"Authorization": "Bearer " + TOKEN}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with opener.open(req, timeout=120) as r:
            body = r.read().decode("utf-8", "replace")
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def collect():
    files = []
    for base, _dirs, names in os.walk(DIST):
        for n in names:
            p = os.path.join(base, n)
            rel = os.path.relpath(p, DIST).replace(os.sep, "/")
            with open(p, "rb") as f:
                raw = f.read()
            files.append(
                {
                    "file": rel,
                    "data": base64.b64encode(raw).decode("ascii"),
                    "encoding": "base64",
                }
            )
    return files


def main():
    files = collect()
    print("files:", len(files), "bytes:", sum(len(f["data"]) for f in files))
    payload = {
        "name": PROJECT,
        "files": files,
        "projectSettings": {"framework": None, "buildCommand": None, "outputDirectory": None},
        "target": "production",
    }
    status, body = call("POST", "https://api.vercel.com/v13/deployments?slug=" + TEAM_SLUG, payload)
    print("POST deployments:", status)
    if status not in (200, 201):
        print(body[:2000])
        return 1
    dep = json.loads(body)
    url = dep.get("url")
    dep_id = dep.get("id")
    print("id:", dep_id)
    print("url:", url)
    print("alias:", dep.get("alias"))
    print("readyState:", dep.get("readyState"))
    print("projectId:", dep.get("projectId"))

    # wait for READY
    for _ in range(40):
        st, b = call("GET", "https://api.vercel.com/v13/deployments/%s?slug=%s" % (dep_id, TEAM_SLUG))
        if st == 200:
            info = json.loads(b)
            state = info.get("readyState")
            if state == "READY":
                print("state READY, aliases:", info.get("alias"))
                break
            if state in ("ERROR", "CANCELED"):
                print("state:", state)
                print(b[:1500])
                return 1
        time.sleep(3)
    else:
        print("timeout waiting READY")

    # public reachability check
    doc = "https://" + url + "/"
    req = urllib.request.Request(doc, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with opener.open(req, timeout=60) as r:
            html = r.read().decode("utf-8", "replace")
        print("GET", doc, r.status, "bytes:", len(html))
        print("reewii links:", html.count("https://reewii.com"))
        print("sample:", html.count("rel=\"nofollow\""), "nofollow attrs")
    except urllib.error.HTTPError as e:
        print("GET", doc, "HTTP", e.code)
        body = e.read().decode("utf-8", "replace")
        print("hint:", body[:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
