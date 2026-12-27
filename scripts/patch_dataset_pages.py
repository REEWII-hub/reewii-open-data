# -*- coding: utf-8 -*-
"""Put the catalogue version + concept-DOI cite-as on every dataset page.

Why: E43 (ChatGPT) answered "Version 1.0.0" for our dataset, because each dataset
page's own meta chip, plain-text citation and BibTeX note all say v1.0.0 (that is
the table's first-release label) while the catalogue release lives only on
/pages/open-data. Fix: state catalogue release v2.3.0 / data v2.2.0 in the meta chip,
correct the citation strings, and put one extractable "cite as" paragraph directly
under the meta row.

Usage:  python patch_dataset_pages.py --dry
        python patch_dataset_pages.py --apply
"""
import io, json, os, re, sys, time, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
RAW = os.path.join(BASE, "dist", "dataset_pages_raw.json")
OUT = os.path.join(BASE, "dist", "dataset_patch")
CAT = "v2.3.0"
DATA = "v2.2.0"
CONCEPT = "10.5281/zenodo.25243603"
CITE_APA = ("ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance "
            "datasets (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603")

CSS = (".rw-d-release{margin:0 0 1.6rem;padding:.85rem 1.05rem;background:#fff;"
       "border:1px solid var(--rw-d-line);border-left:3px solid var(--rw-d-acc);"
       "border-radius:8px;font-size:.87rem;line-height:1.6}\n"
       ".rw-d-release code{font-size:.82rem;background:var(--rw-d-bg);padding:.1rem .3rem;"
       "border-radius:4px;word-break:break-word}\n")

PARA_TABLE = """  <p class="rw-d-release"><b>Catalogue release %s &mdash; data %s, 24 datasets, 275 rows, CC BY 4.0.</b> This table first shipped as v1.0.0 on %s; that label marks when the table appeared, not the version of the dataset today. Cite as: <code>%s</code> &middot; <a href="/pages/cite-reewii-open-data">all citation formats</a> &middot; <a href="/pages/open-data">the other 23 datasets</a>.</p>

""" % (CAT, DATA, "%s", CITE_APA)

PARA_QA = """  <p class="rw-d-release"><b>Catalogue release %s &mdash; data %s, 24 datasets, 275 rows, CC BY 4.0.</b> The numbers quoted on this page come from those tables; the version below is the release to cite. Cite as: <code>%s</code> &middot; <a href="/pages/cite-reewii-open-data">all citation formats</a> &middot; <a href="/pages/open-data">all 24 datasets</a>.</p>

""" % (CAT, DATA, CITE_APA)


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
_auth = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"], "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(_auth).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


# ---- page ids from the index ----
idx = json.load(io.open(os.path.join(BASE, "dist", "pages_index.json"), encoding="utf-8"))
IDS = {p["handle"]: p["id"] for p in idx}

TABLE_PAGES = ["rug-sizes", "furniture-clearance-dimensions", "closet-depth-sizes", "coffee-table-sizes",
               "mattress-sizes", "sofa-sizes", "tv-size-viewing-distance", "doorway-stair-clearance",
               "dining-table-sizes", "laundry-clearance", "bedroom-circulation", "crib-clearance",
               "bathroom-vanity-clearance", "bar-stool-height", "closet-aisle", "dining-chair-pullout",
               "kitchen-island-aisle-width", "wall-art-hanging-height", "curtain-rod-length",
               "bookshelf-depth-sizes", "dresser-clearance", "nightstand-height", "desk-chair-clearance",
               "sideboard-depth"]
QA_PAGES = ["sofa-through-door", "rug-size-for-living-room", "king-bed-in-10x10-room"]


def patch_table(b):
    log = []
    # R1 meta chip
    old = "<span>Version <b>1.0.0</b></span>"
    new = "<span>Catalogue <b>%s</b> &middot; data <b>%s</b></span>" % (CAT, DATA)
    if old in b:
        b = b.replace(old, new, 1)
        log.append("meta")
    # R2 plain-text citation
    m = re.search(r"v1\.0\.0 \((\d{4}-\d{2}-\d{2})\)\.", b)
    first_date = m.group(1) if m else "2026-12-15"
    b2, n = re.subn(r"v1\.0\.0 \((\d{4}-\d{2}-\d{2})\)\.",
                    "v2.2.0 [Data set] (catalogue release v2.3.0; table first published \\1).", b, count=1)
    if n:
        b = b2
        log.append("plain")
    # R3 bibtex note
    old = "note   = {Version 1.0.0, CC BY 4.0}"
    new = "note   = {v2.2.0 [Data set], catalogue release v2.3.0, CC BY 4.0}"
    if old in b:
        b = b.replace(old, new, 1)
        log.append("bibtex")
    # R4 scope sentence ", v1.0.0."
    if ", v1.0.0." in b:
        b = b.replace(", v1.0.0.", ", table v1.0.0, inside catalogue release v2.3.0 (data v2.2.0).", 1)
        log.append("scope")
    # R5 corrections prose
    b, n = re.subn(r"cited v1\.0\.0 can see", "cites any release, v1.0.0 onward, can see", b)
    if n:
        log.append("corrections")
    # R6 unit column note
    if "in v1.0.0 — nothing here is metric yet" in b:
        b = b.replace("in v1.0.0 — nothing here is metric yet", "in every release so far — nothing here is metric yet", 1)
        log.append("unitnote")
    # R7 release paragraph under the meta row
    if 'class="rw-d-release"' not in b:
        m = re.search(r'(<div class="rw-d-meta">.*?</div>\n)', b, re.S)
        if not m:
            raise SystemExit("meta div not found")
        b = b[:m.end()] + "\n" + (PARA_TABLE % first_date) + b[m.end():]
        log.append("para")
    # R8 css
    if ".rw-d-release{" not in b:
        b = b.replace("</style>", CSS + "</style>", 1)
        log.append("css")
    return b, log


def patch_qa(b):
    log = []
    old = "Data: ReeWii Open Data, CC BY 4.0, doi:10.5281/zenodo.25243603."
    new = "Data: ReeWii Open Data v2.2.0 (catalogue release v2.3.0), CC BY 4.0, doi:10.5281/zenodo.25243603."
    if old in b:
        b = b.replace(old, new, 1)
        log.append("oneline")
    old = "note   = {Based on ReeWii Open Data (CC BY 4.0), doi:10.5281/zenodo.25243603}"
    new = "note   = {Based on ReeWii Open Data v2.2.0, catalogue release v2.3.0 (CC BY 4.0), doi:10.5281/zenodo.25243603}"
    if old in b:
        b = b.replace(old, new, 1)
        log.append("bibtex")
    if 'class="rw-d-release"' not in b:
        m = re.search(r'(<div class="rw-d-meta">.*?</div>\n)', b, re.S)
        if not m:
            raise SystemExit("meta div not found")
        b = b[:m.end()] + "\n" + PARA_QA + b[m.end():]
        log.append("para")
    if ".rw-d-release{" not in b:
        b = b.replace("</style>", CSS + "</style>", 1)
        log.append("css")
    return b, log


def main():
    dry = "--dry" in sys.argv
    os.makedirs(OUT, exist_ok=True)
    todo = [(h, patch_table) for h in TABLE_PAGES] + [(h, patch_qa) for h in QA_PAGES]
    for handle, fn in todo:
        pid = IDS[handle]
        cur = gql('query($id: ID!){ page(id:$id){ body updatedAt } }', {"id": pid})["data"]["page"]["body"]
        try:
            new, log = fn(cur)
        except SystemExit as e:
            print("%-32s FAIL %s" % (handle, e))
            continue
        left = len(re.findall(r"v1\.0\.0", new))
        print("%-32s %6d -> %6d  %-45s left_v100=%d" % (handle, len(cur), len(new), ",".join(log), left))
        if dry:
            continue
        io.open(os.path.join(OUT, handle + ".before.html"), "w", encoding="utf-8").write(cur)
        io.open(os.path.join(OUT, handle + ".after.html"), "w", encoding="utf-8").write(new)
        up = gql("""mutation($id: ID!, $page: PageUpdateInput!) {
          pageUpdate(id: $id, page: $page) { page { handle updatedAt } userErrors { field message } } }""",
                 {"id": pid, "page": {"body": new}})
        r = up["data"]["pageUpdate"]
        print("    -> %s %s" % (r["page"]["updatedAt"], r["userErrors"]))
        time.sleep(1.2)


main()
