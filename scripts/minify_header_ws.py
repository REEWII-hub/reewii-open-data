# -*- coding: utf-8 -*-
"""Collapse source-level newlines between tags in the header snippets.

Rule: `>\s*\n\s*<` -> `><`, applied only outside <script>/<style>/<!-- -->/<pre>/<textarea>
and outside {% %} / {{ }} tags. That removes theme indentation, not any intended space
(a single space without a newline is left alone).

Safety gate: after pushing, the visible text tokens of the live header are compared with
a snapshot taken before the change; on any mismatch the backups are restored automatically.

Usage:  python minify_header_ws.py --dry
        python minify_header_ws.py --apply
"""
import io, json, os, re, sys, time, urllib.parse, urllib.request
from html.parser import HTMLParser

ENV_PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
BAK = os.path.join(BASE, "dist", "theme", "backup_minify")
TARGETS = ("sections/header.liquid", "snippets/mega-menu.liquid",
           "snippets/mobile-mega-menu.liquid", "snippets/main-menu.liquid")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}


def env():
    d = {}
    for line in io.open(ENV_PATH, encoding="utf-8-sig"):
        line = line.strip().lstrip("\ufeff")
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E["SHOPIFY_API_VERSION"]
TID = E["SHOPIFY_THEME_ID"].split("/")[-1]
_data = urllib.parse.urlencode({"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
                                "grant_type": "client_credentials"}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=_data,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=40).read())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def get_asset(key):
    u = "https://%s/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (SHOP, VER, TID, urllib.parse.quote(key))
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=90).read())["asset"]["value"]


def put_asset(key, val):
    u = "https://%s/admin/api/%s/themes/%s/assets.json" % (SHOP, VER, TID)
    body = json.dumps({"asset": {"key": key, "value": val}}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=body, headers=H, method="PUT"), timeout=120).read())


PROTECT = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<pre\b.*?</pre>|<textarea\b.*?</textarea>|\{\{.*?\}\}|\{%.*?%\})", re.S)
GAP = re.compile(r">[ \t]*\r?\n[ \t\n]*<")


def minify(src):
    out, last = [], 0
    for m in PROTECT.finditer(src):
        out.append(GAP.sub("><", src[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(GAP.sub("><", src[last:]))
    return "".join(out)


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tokens, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.tokens += data.split()


def header_tokens(html):
    i0 = html.find("</head") + 7
    i1 = html.find("</header") + 9
    p = Text()
    p.feed(html[i0:i1])
    return p.tokens


def live_html():
    return urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=%d" % int(time.time()), headers=UA), timeout=120).read().decode("utf-8", "replace")


APPLY = "--apply" in sys.argv
os.makedirs(BAK, exist_ok=True)
before_tokens = header_tokens(live_html())
print("live header tokens:", len(before_tokens))

plan = []
for key in TARGETS:
    try:
        src = get_asset(key)
    except Exception as e:
        print("skip %-34s (%s)" % (key, e))
        continue
    new = minify(src)
    plan.append((key, src, new))
    print("%-34s %8d -> %8d  (-%d, %.1f%%)" % (key, len(src), len(new), len(src) - len(new),
                                               100.0 * (len(src) - len(new)) / max(1, len(src))))

if not APPLY:
    print("\ndry run; add --apply to push")
    sys.exit(0)

for key, src, new in plan:
    p = os.path.join(BAK, key.replace("/", "__"))
    io.open(p, "w", encoding="utf-8", newline="").write(src)

for key, src, new in plan:
    if src == new:
        continue
    r = put_asset(key, new)
    print("pushed", key, "->", (r.get("asset") or {}).get("updated_at"))

print("waiting 75s for CDN ...")
time.sleep(75)
after = live_html()
after_tokens = header_tokens(after)
i0, i1 = after.find("</head") + 7, after.find("</header") + 9
print("live header chars: %d -> %d" % (len(header_tokens.__self__.__dict__) if False else 0, 0))
print("header chars now:", i1 - i0, "| tokens:", len(after_tokens))
if after_tokens == before_tokens:
    print("VERIFY OK: header text identical")
else:
    print("VERIFY FAIL: text changed -> restoring backups")
    for key, src, new in plan:
        if src != new:
            put_asset(key, src)
            print("restored", key)
