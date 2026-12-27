# -*- utf-8 -*-
"""确认 about-us 的跳转去向与站内引用位置。"""
import re, urllib.request

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        print("   跳转 %s -> %s (%s)" % (req.get_full_url(), newurl, code))
        return None

for opener, label in [(urllib.request.build_opener(urllib.request.ProxyHandler({})), "跟随跳转"),
                      (urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect), "不跟随")]:
    try:
        r = opener.open(urllib.request.Request("https://reewii.com/pages/about-us?cb=21",
                       headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=120)
        print(label, "最终 URL:", r.geturl(), "| status", r.getcode())
    except urllib.request.HTTPError as e:
        print(label, "HTTPError", e.code, e.headers.get("Location"))
    except Exception as e:
        print(label, "ERR", type(e).__name__, e)

o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ["https://reewii.com/?lk=6", "https://reewii.com/pages/about?lk=6"]:
    h = o.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    hits = [m.start() for m in re.finditer(r'/pages/about-us', h)]
    print("\n", u, "| /pages/about-us 命中", len(hits))
    for i in hits[:6]:
        seg = re.sub(r"\s+", " ", h[max(0, i - 160):i + 60])
        print("    ...", seg[-180:])
