# -*- coding: utf-8 -*-
"""Flatten the Kaggle metadata to the layout `datasets version` expects."""
import io, json

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\kaggle_stage\dataset-metadata.json"
d = json.load(io.open(p, encoding="utf-8"))
i = d.get("info", d)
flat = {
    "id": "reewiishop/reewii-open-data",
    "title": i["title"],
    "subtitle": i["subtitle"],
    "description": i["description"],
    "licenses": i.get("licenses") or [{"name": "Attribution 4.0 International (CC BY 4.0)"}],
}
json.dump(flat, io.open(p, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("keys:", list(flat))
print("subtitle len:", len(flat["subtitle"]))
print("desc len:", len(flat["description"]))
print("desc head:", flat["description"][:120].replace("\n", " / "))
