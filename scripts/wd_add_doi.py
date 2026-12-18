import json
import requests

API = "https://www.wikidata.org/w/api.php"
S = requests.Session()
S.headers.update({"User-Agent": "ReeWiiOpenData/1.0 (https://reewii.com; sale@reewii.com)"})
S.proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}


def call(method, params):
    p = dict(params)
    p["format"] = "json"
    if method == "POST":
        r = S.post(API, data=p, timeout=45)
    else:
        r = S.get(API, params=p, timeout=45)
    return r.json()


tok = call("GET", {"action": "query", "meta": "tokens", "type": "login"})["query"]["tokens"]["logintoken"]
print(call("POST", {"action": "login", "lgname": "ReewiiOpenData", "lgpassword": "ReeWii-Wikidata-2026!k9Q", "lgtoken": tok}).get("login", {}).get("result"))
csrf = call("GET", {"action": "query", "meta": "tokens"})["query"]["tokens"]["csrftoken"]

claim = {
    "mainsnak": {
        "snaktype": "value",
        "property": "P356",
        "datavalue": {"value": "10.5281/zenodo.25290889", "type": "string"},
    },
    "type": "statement",
    "rank": "normal",
}
res = call("POST", {"action": "wbeditentity", "id": "Q142765459", "token": csrf, "summary": "add DOI", "data": json.dumps({"claims": [claim]})})
print(json.dumps(res, ensure_ascii=False)[:800])
