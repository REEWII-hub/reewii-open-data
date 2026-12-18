import json, ssl, urllib.request, urllib.error

PROXY = "http://127.0.0.1:7890"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=ctx),
)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ReeWii-OpenData/1.0 (mailto:sale@reewii.com)"})
    try:
        return urllib.request.urlopen  # placeholder
    except Exception:
        pass

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ReeWii-OpenData/1.0 (mailto:sale@reewii.com)"})
    try:
        r = op.open(req, timeout=45)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:200]
    except Exception as e:
        return 0, str(e)[:200]

for wid in ["W7252447215", "W7252573606"]:
    st, body = fetch("https://api.openalex.org/works/" + wid)
    print("=" * 60)
    print(wid, st)
    if st != 200:
        print(body)
        continue
    d = json.loads(body)
    print(" title:", (d.get("title") or "")[:80])
    print(" type:", d.get("type"), "| doi:", d.get("doi"), "| pub_date:", d.get("publication_date"))
    print(" landing:", (d.get("primary_location") or {}).get("landing_page_url"))
    print(" host:", ((d.get("primary_location") or {}).get("source") or {}).get("display_name"))
    for a in d.get("authorships", []):
        au = a.get("author") or {}
        insts = [i.get("display_name") for i in a.get("institutions", [])]
        print("  author:", au.get("display_name"), "| id:", au.get("id"), "| orcid:", au.get("orcid"), "| insts:", insts)
        print("     raw:", a.get("raw_author_name"), "| raw_affil:", (a.get("raw_affiliation_strings") or [])[:2])
    print(" keywords:", [k.get("display_name") for k in (d.get("keywords") or [])][:8])
    print(" topics:", [t.get("display_name") for t in (d.get("topics") or [])][:4])
    print(" cited_by:", d.get("cited_by_count"), "| is_oa:", (d.get("open_access") or {}).get("is_oa"))
    print(" locations:", [l.get("landing_page_url") for l in (d.get("locations") or [])][:5])
