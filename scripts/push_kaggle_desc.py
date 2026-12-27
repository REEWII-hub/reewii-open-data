# -*- coding: utf-8 -*-
"""Push the already-patched Kaggle metadata, then verify the live description."""
import base64, io, json, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
STAGE = os.path.join(ROOT, "dist", "kaggle_stage")

from kaggle.api.kaggle_api_extended import KaggleApi

api = KaggleApi()
api.authenticate()
api.dataset_metadata_update("reewiishop/reewii-open-data", STAGE)
print("metadata update sent")

import urllib.request
kj = json.load(io.open(os.path.join(os.environ["USERPROFILE"], ".kaggle", "kaggle.json"), encoding="utf-8"))
auth = base64.b64encode(("%s:%s" % (kj["username"], kj["key"])).encode()).decode()
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
op.addheaders = [("Authorization", "Basic " + auth), ("User-Agent", "reewii-agent")]
r = op.open(urllib.request.Request("https://www.kaggle.com/api/v1/datasets/view/reewiishop/reewii-open-data"), timeout=45)
d = json.loads(r.read())
desc = d.get("description") or ""
print("live description chars:", len(desc))
print("has DOI:", "25290889" in desc or "25243603" in desc, "| has Cite as:", "Cite as" in desc)
print("live head:", desc[:260].replace("\n", " / "))
print("title unchanged:", d.get("title"))
