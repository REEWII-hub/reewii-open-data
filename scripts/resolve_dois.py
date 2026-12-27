# -*- coding: utf-8 -*-
"""Resolve the two DOIs through DataCite (bypasses zenodo.org / figshare DNS issues)."""
import json, urllib.request

DOIS = ["10.5281/zenodo.25243603", "10.6084/m9.figshare.35336998", "10.7910/DVN/QESCI5"]


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "ReeWii-verify/1.0 (mailto:sale@reewii.com)",
                                             "Accept": "application/vnd.api+json"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "ignore"))


for doi in DOIS:
    print("=" * 70)
    print(doi)
    for ep in ("https://api.datacite.org/dois/" + doi,
               "https://api.crossref.org/works/" + doi):
        try:
            d = get(ep)
            a = d.get("data", {}).get("attributes") or d.get("message") or {}
            titles = a.get("titles") or a.get("title")
            print(" [ok %s]" % ep.split("/")[2])
            print("  title:", json.dumps(titles, ensure_ascii=False)[:300])
            print("  publisher:", a.get("publisher"), "| year:", a.get("publicationYear") or a.get("created", {}).get("date-parts"))
            print("  url:", a.get("url") or a.get("URL"))
            print("  version:", a.get("version"), "| state:", a.get("state"))
            break
        except Exception as e:
            print(" [fail %s] %s" % (ep.split("/")[2], str(e)[:120]))
