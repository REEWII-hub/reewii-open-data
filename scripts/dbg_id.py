# -*- coding: utf-8 -*-
import json, io, http.client, ssl
ROOT=r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env={}
for l in io.open(ROOT+r"\reewii-seo\.env",encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k,v=l.split("=",1); env[k.strip()]=v.strip().strip('"')
HOST=env["SHOPIFY_SHOP"].replace(".myshopify.com","")+".myshopify.com"
P="/admin/api/%s/graphql.json"%env["SHOPIFY_API_VERSION"]
CTX=ssl.create_default_context(); CTX.check_hostname=False; CTX.verify_mode=ssl.CERT_NONE
C=http.client.HTTPSConnection("127.0.0.1",7890,context=CTX,timeout=60); C.set_tunnel(HOST,443)
b=("grant_type=client_credentials&client_id=%s&client_secret=%s"%(env["SHOPIFY_CLIENT_ID"],env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST","/admin/oauth/access_token",body=b,headers={"Content-Type":"application/x-www-form-urlencoded"})
TOK=json.loads(C.getresponse().read().decode())["access_token"]
H={"X-Shopify-Access-Token":TOK,"Content-Type":"application/json"}
pl=json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\title-plan.json",encoding="utf-8"))
print("sample id field:", pl[0]["id"])
q='query($id:ID!){product(id:$id){id title handle}}'
C.request("POST",P,body=json.dumps({"query":q,"variables":{"id":pl[0]["id"]}}).encode(),headers=H)
print(json.dumps(json.loads(C.getresponse().read().decode()))[:400])
