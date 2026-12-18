import json, os, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read()
fields = {}
for line in raw.splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        fields[k.strip()] = v.strip()
user = fields.get("username", "")
pwd = fields.get("password", "")
print("username:", user)
print("password form:", "ghp/gho token" if pwd.startswith(("ghp_", "gho_", "github_pat")) else f"other ({len(pwd)} chars)")

proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
opener.addheaders = [
    ("Authorization", f"Basic " + __import__("base64").b64encode(f"{user}:{pwd}".encode()).decode()),
    ("Accept", "application/vnd.github+json"),
    ("User-Agent", "reewii-agent"),
]

def get(path):
    req = urllib.request.Request("https://api.github.com" + path)
    with opener.open(req, timeout=30) as r:
        return r.status, dict(r.headers), json.loads(r.read().decode())

for path in ["/user", "/repos/REEWII-hub/reewii-open-data"]:
    try:
        st, hd, body = get(path)
        if path == "/user":
            print(f"{path} -> {st} login={body.get('login')} plan={body.get('plan', {}).get('name')}")
            print("  scopes:", hd.get("X-OAuth-Scopes", "(none reported)"))
        else:
            print(f"{path} -> {st} private={body.get('private')} default_branch={body.get('default_branch')} perms={body.get('permissions')}")
    except urllib.error.HTTPError as e:
        print(f"{path} -> HTTP {e.code}: {e.read().decode()[:200]}")
    except Exception as e:
        print(f"{path} -> FAIL {type(e).__name__}: {e}")
