# -*- utf-8 -*-
"""只在正文“非样式文本”里找 14 天/$/minimum 表述，评估改法。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) {
  pages(first: 3, query: $q) {
    nodes {
      id handle title body
      metafields(first: 10) { nodes { namespace key value } }
    }
  }
}
"""
for handle in ["help-center-returns", "help-center", "faq", "about", "about-us"]:
    n = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]
    body = n["body"] or ""
    plain = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    plain = re.sub(r"<script[\s\S]*?</script>", " ", plain, flags=re.I)
    plain = re.sub(r"<[^>]+>", " ", plain)
    plain = re.sub(r"&nbsp;", " ", plain)
    plain = re.sub(r"\s+", " ", plain)
    print("==", handle, n["id"], "| title:", n["title"], "| 正文可读字符", len(plain))
    for p in [r"14[-\s]day[s]?", r"14\s*days?", r"\$\s*\d+(\.\d+)?", r"minimum"]:
        ms = list(re.finditer(p, plain, re.I))
        if ms:
            print("   规则", p, "命中", len(ms))
            for m in ms[:4]:
                print("     ...", plain[max(0, m.start() - 100):m.end() + 100].strip())
    for mf in n["metafields"]["nodes"]:
        v = mf["value"] or ""
        if mf["key"].startswith("faq") and re.search(r"14", v):
            print("   MF", mf["namespace"], mf["key"], "含 14")
            for m in re.finditer(r"14", v):
                print("     ...", v[max(0, m.start() - 80):m.end() + 80])
