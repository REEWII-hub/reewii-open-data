# -*- utf-8 -*-
"""打印 llms-txt 与 open-data-changelog 的可读正文全文，用于写问答。"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = 'query($q:String!){pages(first:3,query:$q){nodes{handle body}}}'
for h in ["llms-txt", "open-data-changelog"]:
    body = gql(Q, {"q": "handle:%s" % h})["pages"]["nodes"][0]["body"] or ""
    plain = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    plain = re.sub(r"<script[\s\S]*?</script>", " ", plain, flags=re.I)
    plain = re.sub(r"<[^>]+>", "\n", plain)
    plain = re.sub(r"&nbsp;", " ", plain)
    plain = re.sub(r"\n{2,}", "\n", plain).strip()
    print("=" * 30, h, "=" * 30)
    print(plain)
    print()
