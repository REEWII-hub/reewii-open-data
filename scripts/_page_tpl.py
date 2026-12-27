# -*- utf-8 -*-
"""查页面 templateSuffix"""
import json, sys
sys.path.insert(0, 'scripts')
from _shop_api import gql

H = ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance", "lighting-placement", "llms-txt"]
q = """
query($q:String!){ pages(first:12, query:$q){ nodes{ handle title templateSuffix isPublished } } }
"""
for h in H:
    try:
        d = gql(q, {"q": "handle:%s" % h})
        for n in d["pages"]["nodes"]:
            print(n)
    except Exception as e:
        print(h, "ERR", str(e)[:200]); break
