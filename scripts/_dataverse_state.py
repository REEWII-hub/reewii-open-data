# -*- coding: utf-8 -*-
import json, urllib.request

url = "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/QESCI5"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; reewii-check/1.0)",
                                           "Accept": "application/json"})
try:
    d = json.load(urllib.request.urlopen(req, timeout=60))
    v = d["data"]["latestVersion"]
    print("version", v["versionNumber"], v["versionMinorNumber"], "files", len(v["files"]),
          "released", v.get("releaseTime"))
    for f in v["files"][:30]:
        print("  ", f["dataFile"]["filename"])
    print("total files listed:", len(v["files"]))
except Exception as e:
    print("ERR", type(e).__name__, e)
