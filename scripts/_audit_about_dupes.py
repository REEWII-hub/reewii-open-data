# -*- utf-8 -*-
"""对比 about-us 与 about 两个页面：内容、站内链接来源、sitemap 收录、canonical。"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) {
  pages(first: 3, query: $q) {
    nodes { id handle title isPublished createdAt updatedAt
      body
      metafields(first: 8) { nodes { namespace key value } } }
  }
}
"""
for h in ["about-us", "about"]:
    n = gql(Q, {"q": "handle:%s" % h})["pages"]["nodes"][0]
    plain = re.sub(r"<style[\s\S]*?</style>", " ", n["body"] or "", flags=re.I)
    plain = re.sub(r"<script[\s\S]*?</script>", " ", plain, flags=re.I)
    plain = re.sub(r"<[^>]+>", " ", plain)
    plain = re.sub(r"\s+", " ", plain).strip()
    mf = {m["key"].split(".")[-1]: (m["value"] or "")[:70] for m in n["metafields"]["nodes"]}
    print("==", h, n["id"])
    print("   title:", n["title"], "| published:", n["isPublished"], "| created:", n["createdAt"], "| updated:", n["updatedAt"])
    print("   body 可读字符:", len(plain))
    print("   metafields:", mf)

# 首页 + 页脚说明里的链接来源
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
home = o.open(urllib.request.Request("https://reewii.com/?lk=5", headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
print("\n首页内 /pages/about-us 出现:", home.count('/pages/about-us'),
      "| /pages/about\" 出现:", len(re.findall(r'/pages/about["?]', home)))

# sitemap
sm = o.open(urllib.request.Request("https://reewii.com/sitemap.xml", headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=90).read().decode("utf-8", "replace")
subs = re.findall(r"<loc>([^<]+)</loc>", sm)
print("sitemap 子图:", subs)
for s in subs:
    if "pages" in s or s.rstrip("/").endswith("sitemap_pages_1"):
        sub = o.open(urllib.request.Request(s, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=120).read().decode("utf-8", "replace")
        locs = re.findall(r"<loc>([^<]+)</loc>", sub)
        hit = [l for l in locs if l.rstrip("/").endswith("/pages/about-us") or l.rstrip("/").endswith("/pages/about")]
        print("  ", s, "共", len(locs), "条 | about 相关:", hit)
        break
