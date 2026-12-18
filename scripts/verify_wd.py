import json
import requests

S = requests.Session()
S.headers.update({"User-Agent": "ReeWiiOpenData/1.0 (https://reewii.com)"})
S.proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
API = "https://www.wikidata.org/w/api.php"


def show(qid):
    r = S.get(
        API,
        params={
            "action": "wbgetentities",
            "ids": qid,
            "props": "labels|descriptions|aliases|claims|sitelinks",
            "languages": "en",
            "format": "json",
        },
        timeout=45,
    ).json()
    e = r["entities"][qid]
    print("==", qid, e.get("labels", {}).get("en", {}).get("value"), "|", e.get("descriptions", {}).get("en", {}).get("value"))
    for pid, claims in sorted(e.get("claims", {}).items()):
        for c in claims:
            dv = c["mainsnak"].get("datavalue", {}).get("value")
            if isinstance(dv, dict) and dv.get("id"):
                dv = dv["id"]
            print("   ", pid, "=", dv)
    print("    sitelinks:", list(e.get("sitelinks", {}).keys()))


for q in ["Q142764745", "Q142765459"]:
    show(q)
