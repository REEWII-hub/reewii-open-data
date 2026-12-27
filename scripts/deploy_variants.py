#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Push the per-platform mirror builds in dist/mirrors/<site>/ to their hosts.

Usage:
    python scripts/deploy_variants.py netlify
    python scripts/deploy_variants.py vercel
    python scripts/deploy_variants.py neocities
    python scripts/deploy_variants.py hf

Each build folder already contains index.html (self-canonical), sitemap.xml,
robots.txt and data/*.csv, so a deploy here replaces the old cross-canonical
page with an indexable one.
"""
import base64
import io
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROXY = "http://127.0.0.1:7890"

OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
)


def read_token(name):
    p = os.path.join(ROOT, name)
    if not os.path.exists(p):
        sys.exit("missing token file: " + p)
    return open(p, encoding="utf-8").read().strip()


def src_dir(site):
    d = os.path.join(ROOT, "dist", "mirrors", site)
    if not os.path.isdir(d):
        sys.exit("missing build dir: " + d)
    return d


def walk_files(d):
    for base, _dirs, names in os.walk(d):
        for n in names:
            p = os.path.join(base, n)
            yield p, os.path.relpath(p, d).replace(os.sep, "/")


# ----------------------------------------------------------------- netlify
def deploy_netlify():
    token = read_token(".netlify_token")
    d = src_dir("netlify")
    api = "https://api.netlify.com/api/v1"

    def call(method, url, body=None, ctype="application/json"):
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Authorization", "Bearer " + token)
        req.add_header("Content-Type", ctype)
        req.add_header("User-Agent", "reewii-agent")
        try:
            with OPENER.open(req, timeout=120) as r:
                txt = r.read().decode()
                return r.status, (json.loads(txt) if txt.strip().startswith(("{", "[")) else txt)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:500]

    st, sites = call("GET", api + "/sites")
    if st != 200:
        sys.exit("list sites failed: %s %s" % (st, sites))
    site = None
    for s in sites:
        if s.get("name") == "reewii-open-data-explorer":
            site = s
            break
    if not site:
        sys.exit("site reewii-open-data-explorer not found")
    print("site id:", site["id"], site.get("ssl_url") or site.get("url"))

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in walk_files(d):
            z.write(p, rel)
    payload = buf.getvalue()
    print("zip bytes:", len(payload))

    st, dep = call("POST", "%s/sites/%s/deploys" % (api, site["id"]), payload, "application/zip")
    if st not in (200, 201):
        sys.exit("deploy failed: %s %s" % (st, dep))
    print("deploy:", dep.get("id"), dep.get("state"))
    dep_id = dep["id"]
    for i in range(25):
        time.sleep(4)
        st, cur = call("GET", "%s/deploys/%s" % (api, dep_id))
        state = cur.get("state") if isinstance(cur, dict) else "?"
        print("  poll", i, state)
        if state in ("ready", "error"):
            return state == "ready"
    return False


# ------------------------------------------------------------------ vercel
def deploy_vercel():
    token = read_token(".vercel_token")
    d = src_dir("vercel")
    files = []
    for p, rel in walk_files(d):
        with open(p, "rb") as fh:
            raw = fh.read()
        files.append({"file": rel, "data": base64.b64encode(raw).decode("ascii"),
                      "encoding": "base64"})
    print("files:", len(files), "b64 bytes:", sum(len(f["data"]) for f in files))

    payload = {
        "name": "reewii-open-data-explorer",
        "files": files,
        "projectSettings": {"framework": None, "buildCommand": None, "outputDirectory": None},
        "target": "production",
    }
    url = "https://api.vercel.com/v13/deployments?slug=reewii"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Content-Type", "application/json")
    try:
        with OPENER.open(req, timeout=180) as r:
            dep = json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        sys.exit("POST deployments %s: %s" % (e.code, e.read().decode()[:800]))

    dep_id = dep.get("id")
    print("id:", dep_id, "url:", dep.get("url"), "state:", dep.get("readyState"))
    for _ in range(40):
        st_url = "https://api.vercel.com/v13/deployments/%s?slug=reewii" % dep_id
        req = urllib.request.Request(st_url)
        req.add_header("Authorization", "Bearer " + token)
        try:
            with OPENER.open(req, timeout=60) as r:
                info = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            print("poll err", e.code)
            time.sleep(3)
            continue
        state = info.get("readyState")
        if state == "READY":
            print("READY aliases:", info.get("alias"))
            return True
        if state in ("ERROR", "CANCELED"):
            print("state:", state)
            return False
        time.sleep(3)
    return False


# --------------------------------------------------------------- neocities
def deploy_neocities():
    cred_path = os.path.join(ROOT, ".neocities_cred")
    raw = open(cred_path, encoding="utf-8").read().strip()
    user, _, pwd = raw.partition(":")
    d = src_dir("neocities")

    boundary = "----reewii" + base64.urlsafe_b64encode(os.urandom(12)).decode().rstrip("=")
    chunks = []
    count = 0
    for p, rel in walk_files(d):
        ctype = mimetypes.guess_type(p)[0] or "application/octet-stream"
        if p.endswith(".csv"):
            ctype = "text/csv"
        chunks.append(("--" + boundary + "\r\n").encode())
        chunks.append(('Content-Disposition: form-data; name="%s"; filename="%s"\r\n'
                       % (rel, os.path.basename(rel))).encode())
        chunks.append(("Content-Type: %s\r\n\r\n" % ctype).encode())
        chunks.append(open(p, "rb").read())
        chunks.append(b"\r\n")
        count += 1
    chunks.append(("--" + boundary + "--\r\n").encode())
    body = b"".join(chunks)
    print("uploading files:", count, "bytes:", len(body))

    token = base64.b64encode(("%s:%s" % (user, pwd)).encode()).decode()
    req = urllib.request.Request("https://neocities.org/api/upload", data=body, method="POST")
    req.add_header("Authorization", "Basic " + token)
    req.add_header("Content-Type", "multipart/form-data; boundary=" + boundary)
    try:
        with OPENER.open(req, timeout=180) as r:
            print("status:", r.status, r.read().decode()[:800])
            return True
    except urllib.error.HTTPError as e:
        print("http error:", e.code, e.read().decode()[:800])
        return False


# ---------------------------------------------------------------------- hf
def deploy_hf():
    token = read_token(".hf_token")
    d = src_dir("hf")
    from huggingface_hub import HfApi
    api = HfApi(token=token)
    repo = "reewii/reewii-open-data-explorer"
    info = api.repo_info(repo_id=repo, repo_type="space")
    print("space:", info.id, "sdk:", getattr(info, "sdk", "?"))
    out = api.upload_folder(
        folder_path=d,
        repo_id=repo,
        repo_type="space",
        commit_message="Self-canonical index.html, sitemap and robots for the open-data directory",
    )
    print("commit:", getattr(out, "commit_url", out))
    return True


def main():
    site = sys.argv[1] if len(sys.argv) > 1 else ""
    fn = {"netlify": deploy_netlify, "vercel": deploy_vercel,
          "neocities": deploy_neocities, "hf": deploy_hf}.get(site)
    if not fn:
        sys.exit("usage: deploy_variants.py netlify|vercel|neocities|hf")
    ok = fn()
    print("RESULT", site, "OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
