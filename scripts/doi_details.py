# -*- coding: utf-8 -*-
"""Full DataCite metadata for the release-of-record DOIs."""
import json, urllib.request

for doi in ("10.5281/zenodo.25243603", "10.6084/m9.figshare.35336998", "10.7910/DVN/QESCI5"):
    req = urllib.request.Request("https://api.datacite.org/dois/" + doi,
                                 headers={"User-Agent": "ReeWii-verify/1.0 (mailto:sale@reewii.com)",
                                          "Accept": "application/vnd.api+json"})
    a = json.loads(urllib.request.urlopen(req, timeout=40).read())["data"]["attributes"]
    print("=" * 70)
    print(doi, "|", a.get("titles")[0]["title"])
    print(" version:", a.get("version"), "| published:", a.get("published"),
          "| created:", a.get("created"), "| updated:", a.get("updated"))
    print(" creators:", [c.get("name") for c in a.get("creators", [])])
    print(" rights:", [(r.get("rights"), r.get("rightsIdentifier")) for r in a.get("rightsList", [])])
    print(" sizes:", a.get("sizes"), "| formats:", a.get("formats"))
    print(" related:", [(r.get("relationType"), r.get("relatedIdentifier")) for r in a.get("relatedIdentifiers", [])][:6])
    for d in a.get("descriptions", [])[:2]:
        print(" desc[%s]:" % d.get("descriptionType"), " ".join(d.get("description", "").split())[:600])
