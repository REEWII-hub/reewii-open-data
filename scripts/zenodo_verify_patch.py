# -*- coding: utf-8 -*-
"""核验 Zenodo 25290889 改完后的状态（公开 API）"""
import json, urllib.request

UA = {"User-Agent": "Mozilla/5.0 Chrome/131.0", "Accept": "application/json"}
OP = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))

def get(u):
    return json.loads(OP.open(urllib.request.Request(u, headers=UA), timeout=90).read().decode())

r = get("https://zenodo.org/api/records/25290889")
md = r["metadata"]
desc = md["description"]
print("id", r["id"], "| version", md.get("version"), "| doi", r["doi"], "| concept", r["conceptdoi"])
print("state:", r.get("status"), "| modified:", r.get("modified"))
print("desc len", len(desc), "| has 25243604:", "25243604" in desc, "| has 25243603:", "25243603" in desc)
print("creators:", [c.get("person_or_org", {}).get("name") or c.get("name") for c in md.get("creators", [])])
print("resource_type:", md.get("resource_type"), "| rights:", md.get("rights") or md.get("license"))
fl = r.get("files")
print("files:", (len(fl) if isinstance(fl, list) else len((fl or {}).get("entries", {}))), "| publisher:", md.get("publisher"))
print("related:", [(x.get("identifier"), (x.get("relation_type") or {}).get("id") or x.get("relation")) for x in md.get("related_identifiers", [])])

v = get("https://zenodo.org/api/records/25290889/versions")
print("versions:", [(h["id"], h["metadata"].get("version")) for h in v["hits"]["hits"]])
print("HEAD:", desc[:200])
