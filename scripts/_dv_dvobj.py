# -*- coding: utf-8 -*-
import json, os, requests
TOK = os.environ["DATAVERSE_TOKEN"]
S = requests.Session(); S.headers.update({"User-Agent": "reewii-dataverse-sync/1.0"})
h = {"X-Dataverse-key": TOK}
B = "https://dataverse.harvard.edu"

for path in ["/api/dataverses/reewii", "/api/dataverses/reewii/assignments",
             "/api/dataverses/reewii/contents", "/api/datasets/14559893/roles"]:
    try:
        r = S.get(B + path, headers=h, timeout=60)
        body = r.text[:600]
        print(path, "->", r.status_code)
        print("   ", body.replace("\n", " ")[:600])
    except Exception as e:
        print(path, "ERR", e)
