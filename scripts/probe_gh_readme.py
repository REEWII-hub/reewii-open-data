# -*- coding: utf-8 -*-
"""Probe GitHub: auth, live README head, and whether the local README matches remote."""
import base64, io, json, os, sys, urllib.request, urllib.error

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
fields = {}
for line in io.open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig"):
    if "=" in line:
        k, v = line.split("=", 1)
        fields[k.strip()] = v.strip()
USER, TOK = fields.get("username", ""), fields.get("password", "")
print("user:", USER, "| token prefix:", TOK[:4], "len", len(TOK))


def opener(proxy=None):
    h = {"Authorization": "token " + TOK, "Accept": "application/vnd.github+json",
         "User-Agent": "reewii-agent"}
    if proxy:
        o = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    else:
        o = urllib.request.build_opener()
    o.addheaders = list(h.items())
    return o


for label, proxy in (("direct", None), ("proxy7890", "http://127.0.0.1:7890")):
    try:
        o = opener(proxy)
        r = o.open(urllib.request.Request("https://api.github.com/user"), timeout=25)
        me = json.loads(r.read())
        print("%s -> %s login=%s" % (label, r.status, me.get("login")))
        GITHUB, MODE = o, label
        break
    except Exception as e:
        print("%s -> FAIL %s: %s" % (label, type(e).__name__, e))

REPO = "REEWII-hub/reewii-open-data"
try:
    r = GITHUB.open(urllib.request.Request("https://api.github.com/repos/%s/contents/README.md" % REPO), timeout=30)
    d = json.loads(r.read())
    live = base64.b64decode(d["content"]).decode("utf-8")
    local = io.open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    print("remote bytes:", len(live), "| sha:", d["sha"][:10], "| local bytes:", len(local))
    print("identical:", live.replace("\r\n", "\n").strip() == local.replace("\r\n", "\n").strip())
    print("---- remote first 12 lines ----")
    print("\n".join(live.splitlines()[:12]))
    io.open(os.path.join(ROOT, "dist", "gh_readme_live.md"), "w", encoding="utf-8").write(live)
except urllib.error.HTTPError as e:
    print("readme FAIL", e.code, e.read().decode()[:200])
