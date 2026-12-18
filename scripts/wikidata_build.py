#!/usr/bin/env python3
"""Create / enrich Wikidata items for ReeWii via MediaWiki API.

Usage:
  python wikidata_build.py search <term>       # look up QIDs
  python wikidata_build.py enrich              # add claims to org item + create dataset item
"""
import json
import sys

import requests

USER = "ReewiiOpenData"
PW = "ReeWii-Wikidata-2026!k9Q"
API = "https://www.wikidata.org/w/api.php"
PROXIES = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}

ORG_QID = "Q142764745"

S = requests.Session()
S.headers.update(
    {"User-Agent": "ReeWiiOpenData/1.0 (https://reewii.com; sale@reewii.com) python-requests"}
)
S.proxies = PROXIES


def get(params):
    p = dict(params)
    p["format"] = "json"
    r = S.get(API, params=p, timeout=45)
    r.raise_for_status()
    return r.json()


def post(params, data):
    p = dict(params)
    p["format"] = "json"
    body = dict(data)
    body.update(p)
    r = S.post(API, data=body, timeout=45)
    r.raise_for_status()
    return r.json()


def login():
    tok = get({"action": "query", "meta": "tokens", "type": "login"})["query"]["tokens"]["logintoken"]
    r = post({"action": "login"}, {"lgname": USER, "lgpassword": PW, "lgtoken": tok})
    res = r.get("login", {}).get("result")
    print("login:", res, r.get("login", {}).get("reason", ""))
    return res == "Success"


def csrf():
    return get({"action": "query", "meta": "tokens"})["query"]["tokens"]["csrftoken"]


def search(term, limit=5):
    r = get({"action": "wbsearchentities", "search": term, "language": "en", "limit": limit, "type": "item"})
    out = []
    for h in r.get("search", []):
        out.append((h["id"], h.get("label", ""), h.get("description", "")))
    return out


def claim_item(pid, qid):
    return {
        "mainsnak": {
            "snaktype": "value",
            "property": pid,
            "datavalue": {
                "value": {"entity-type": "item", "numeric-id": int(qid[1:]), "id": qid},
                "type": "wikibase-entityid",
            },
        },
        "type": "statement",
        "rank": "normal",
    }


def claim_str(pid, value):
    return {
        "mainsnak": {
            "snaktype": "value",
            "property": pid,
            "datavalue": {"value": value, "type": "string"},
        },
        "type": "statement",
        "rank": "normal",
    }


def claim_url(pid, url):
    return claim_str(pid, url)


def existing_props(qid):
    r = get({"action": "wbgetentities", "ids": qid, "props": "claims"})
    claims = r["entities"][qid].get("claims", {})
    return set(claims.keys()), claims


def add_claims(qid, claims, summary):
    token = csrf()
    data = {"claims": claims}
    r = post(
        {"action": "wbeditentity", "id": qid, "token": token, "summary": summary, "bot": "1"},
        {"data": json.dumps(data)},
    )
    if "error" in r:
        print("ERROR", r["error"])
        return False
    print("OK", qid, "now has claims:", sorted(r["entity"].get("claims", {}).keys()))
    return True


def create_item(label, desc, aliases, claims, summary):
    token = csrf()
    data = {
        "labels": {"en": {"language": "en", "value": label}},
        "descriptions": {"en": {"language": "en", "value": desc}},
        "aliases": {"en": [{"language": "en", "value": a} for a in aliases]},
        "claims": claims,
    }
    r = post(
        {"action": "wbeditentity", "new": "item", "token": token, "summary": summary},
        {"data": json.dumps(data)},
    )
    if "error" in r:
        print("ERROR", r["error"])
        return None
    qid = r["entity"]["id"]
    print("CREATED", qid, label)
    return qid


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "search"
    if cmd == "search":
        for term in sys.argv[2:]:
            print("==", term)
            for row in search(term):
                print("  ", row)
        return

    if not login():
        print("login failed, abort")
        return

    if cmd == "props":
        ids = "|".join(sys.argv[2:])
        r = get({"action": "wbgetentities", "ids": ids, "props": "labels|datatype"})
        for pid, ent in r["entities"].items():
            lab = ent.get("labels", {}).get("en", {}).get("value")
            print(pid, "|", lab, "|", ent.get("datatype"))
        return

    if cmd == "enrich":
        have, _ = existing_props(ORG_QID)
        print("org existing props:", sorted(have))
        new = []
        if "P31" not in have:
            new.append(claim_item("P31", "Q4830453"))      # instance of: business
        if "P452" not in have:
            new.append(claim_item("P452", "Q104817981"))   # industry: furniture retailer
        if "P856" not in have:
            new.append(claim_url("P856", "https://reewii.com"))
        if "P2088" not in have:
            new.append(claim_str("P2088", "treelen-international-limited"))
        if new:
            add_claims(ORG_QID, new, "add basic statements for furniture retailer")
        else:
            print("org already has all target props")

    if cmd == "dataset":
        r = get({"action": "wbsearchentities", "search": "ReeWii Open Data", "language": "en", "limit": 5, "type": "item"})
        hits = r.get("search", [])
        print("existing search:", [(h["id"], h.get("label"), h.get("description")) for h in hits])
        qid = None
        for h in hits:
            if (h.get("label") or "").lower() == "reewii open data":
                qid = h["id"]
                break
        if qid:
            print("reuse existing item", qid)
            have, _ = existing_props(qid)
            new = []
            if "P31" not in have:
                new.append(claim_item("P31", "Q1172284"))
            if "P123" not in have:
                new.append(claim_item("P123", "Q22661177"))
            if "P275" not in have:
                new.append(claim_item("P275", "Q20007257"))
            if "P356" not in have:
                new.append(claim_str("P356", "10.5281/zenodo.25290889"))
            if "P856" not in have:
                new.append(claim_url("P856", "https://reewii.com/pages/open-data"))
            if new:
                add_claims(qid, new, "add dataset statements")
        else:
            claims = [
                claim_item("P31", "Q1172284"),      # data set
                claim_item("P123", "Q22661177"),    # publisher: Zenodo
                claim_item("P275", "Q20007257"),    # license: CC BY 4.0
                claim_str("P356", "10.5281/zenodo.25290889"),
                claim_url("P856", "https://reewii.com/pages/open-data"),
            ]
            create_item(
                "ReeWii Open Data",
                "open dataset of US furniture dimensions and clearances",
                ["ReeWii Open Data Explorer"],
                claims,
                "create item for open furniture-dimension dataset",
            )


if __name__ == "__main__":
    main()
