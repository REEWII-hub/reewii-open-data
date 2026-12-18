import json, ssl, urllib.request, urllib.error

PROXY = "http://127.0.0.1:7890"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=ctx),
)

def get(url, timeout=45):
    req = urllib.request.Request(url, headers={
        "User-Agent": "ReeWii-OpenData/1.0 (mailto:sale@reewii.com)",
        "Accept": "application/json",
    })
    try:
        r = op.open(req, timeout=timeout)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except Exception as e:
        return 0, str(e)[:200]

DOIS = {
    "zenodo_version": "10.5281/zenodo.25290889",
    "zenodo_concept": "10.5281/zenodo.25243603",
    "dataverse": "10.7910/DVN/QESCI5",
    "figshare": "10.6084/m9.figshare.35336998",
}

print("=" * 60)
print("OPENALEX")
for name, doi in DOIS.items():
    st, body = get("https://api.openalex.org/works/doi:" + doi)
    if st == 200:
        d = json.loads(body)
        print(f"  {name}: FOUND id={d.get('id')} type={d.get('type')} cited={d.get('cited_by_count')}")
    else:
        print(f"  {name}: {st} {body[:120]}")

st, body = get("https://api.openalex.org/institutions?search=ReeWii")
print("  institution search 'ReeWii':", st, body[:150] if st != 200 else json.loads(body).get("meta"))

print("=" * 60)
print("SEMANTIC SCHOLAR")
for name, doi in DOIS.items():
    st, body = get("https://api.semanticscholar.org/graph/v1/paper/DOI:" + doi + "?fields=title,year,externalIds,citationCount")
    print(f"  {name}: {st} {body[:200]}")

print("=" * 60)
print("DATACITE")
for name, doi in DOIS.items():
    st, body = get("https://api.datacite.org/dois/" + doi)
    if st == 200:
        d = json.loads(body)["data"]["attributes"]
        print(f"  {name}: OK title={(d.get('titles') or [{}])[0].get('title','')[:60]} creators={[c.get('name') for c in (d.get('creators') or [])]}")
        rel = d.get("relatedIdentifiers") or []
        print(f"      relatedIdentifiers: {[(r.get('relatedIdentifierType'), r.get('relationType'), r.get('relatedIdentifier')) for r in rel][:6]}")
    else:
        print(f"  {name}: {st} {body[:120]}")
