# -*- utf-8 -*-
"""抽取指定页面的 H2 段落正文（跳过表格与商品区），用于按页面口径写 FAQ。"""
import re, sys, urllib.request, html
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0"}
h = sys.argv[1]
raw = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=s1" % h, headers=UA), timeout=120).read().decode("utf-8", "ignore")
raw = re.sub(r"<script[\s\S]*?</script>", " ", raw)
raw = re.sub(r"<style[\s\S]*?</style>", " ", raw)
# 切到正文：第一个 <h1 之后
i = raw.find("<h1")
raw = raw[i:] if i > 0 else raw
parts = re.split(r"<h2[^>]*>", raw)
for seg in parts[1:]:
    head = re.sub(r"<[^>]+>", "", seg.split("</h2>")[0]).strip()
    body = seg.split("</h2>")[1] if "</h2>" in seg else ""
    body = re.sub(r"<table[\s\S]*?</table>", " [TABLE] ", body)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()
    print("\n###", head, "|", len(txt), "chars")
    print(txt[:1500])
