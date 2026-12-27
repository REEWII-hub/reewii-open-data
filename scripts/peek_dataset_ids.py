# -*- coding: utf-8 -*-
"""What exactly do identifier / sameAs / citation / distribution hold on data pages?"""
import io, json
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
rows = json.load(io.open(DIST + r"\dataset_json_backup_20261220.json", encoding="utf-8"))
for n in rows[:3] + [r for r in rows if r["handle"] == "mattress-sizes"]:
    j = json.loads(n["ds"]["value"])
    print("=" * 70)
    print(n["handle"])
    print(" identifier:", json.dumps(j.get("identifier"), ensure_ascii=False)[:300])
    print(" sameAs    :", json.dumps(j.get("sameAs"), ensure_ascii=False)[:400])
    print(" citation  :", json.dumps(j.get("citation"), ensure_ascii=False)[:200])
    print(" dist n    :", len(j.get("distribution") or []))
# check DOI coverage across all
miss = [n["handle"] for n in rows if "10.5281" not in json.dumps(json.loads(n["ds"]["value"]))]
print("\npages without a Zenodo DOI in their JSON:", len(miss), miss[:30])
