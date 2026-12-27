# -*- coding: utf-8 -*-
import json, os, requests
TOK = os.environ["DATAVERSE_TOKEN"]
S = requests.Session()
S.headers.update({"User-Agent": "reewii-dataverse-sync/1.0"})
h = {"X-Dataverse-key": TOK}
BASE = "https://dataverse.harvard.edu"
PID = "doi:10.7910/DVN/QESCI5"

r = S.get(BASE + "/api/datasets/:persistentId/", params={"persistentId": PID}, headers=h, timeout=60)
d = r.json()["data"]
print("top keys:", sorted(d.keys()))
v = d["latestVersion"]
print("versionState:", v.get("versionState"), "| version:", v["versionNumber"], v["versionMinorNumber"])
print("createTime:", v.get("createTime"), "| releaseTime:", v.get("releaseTime"))
print("license:", (v.get("license") or {}).get("name"))
for f in v["metadataBlocks"]["citation"].get("fields", []):
    if f["typeName"] in ("title", "author", "datasetContact", "depositor"):
        print(f["typeName"], "->", json.dumps(f["value"], ensure_ascii=False)[:300])

me = S.get(BASE + "/api/users/:me", headers=h, timeout=60).json()["data"]
print("\nme id:", me.get("id"), "identifier:", me.get("identifier"), "email:", me.get("email"))

# 该数据集所在 collection
alias = S.get(BASE + "/api/datasets/:persistentId/", params={"persistentId": PID}, timeout=60).json()["data"]
print("dataset id field:", d.get("id"), "| protocol:", d.get("protocol"), "| authority:", d.get("authority"))

for path in ["/api/datasets/%s/userPermissions" % d.get("id"),
             "/api/datasets/%s/versions/1.0" % d.get("id")]:
    try:
        rr = S.get(BASE + path, headers=h, timeout=60)
        print(path, "->", rr.status_code, rr.text[:200])
    except Exception as e:
        print(path, "ERR", e)
