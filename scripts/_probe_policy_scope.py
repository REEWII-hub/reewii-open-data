# -*- coding: utf-8 -*-
"""Try updating the shipping policy body through Admin API (tests write_legal_policies scope)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query { shop { shopPolicies { type body } } }
"""
try:
    d = gql(Q)
    for p in d["shop"]["shopPolicies"]:
        body = (p.get("body") or "")
        print("%-16s len=%d $8=%s $40=%s" % (p["type"], len(body), "$8" in body, "$40" in body))
except Exception as e:
    print("read FAIL:", str(e)[:300])

M = """
mutation($type: ShopPolicyType!, $body: String!) {
  shopPolicyUpdate(shopPolicy: {type: $type, body: $body}) { shopPolicy { type } userErrors { field message } }
}"""
try:
    d = gql(M, {"type": "SHIPPING_POLICY", "body": "test"})
    print("write result:", d)
except Exception as e:
    print("write FAIL:", str(e)[:300])
