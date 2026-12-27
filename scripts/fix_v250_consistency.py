# -*- coding: utf-8 -*-
"""v2.5.0 口径收口：把版本巡检点出的 4 处站内旧口径改到线上。

用法:
  python scripts/fix_v250_consistency.py footer   [--apply]
  python scripts/fix_v250_consistency.py catalog  [--apply]
  python scripts/fix_v250_consistency.py changelog [--apply]
  python scripts/fix_v250_consistency.py lighting [--apply]
  python scripts/fix_v250_consistency.py all      [--apply]
"""
import io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
OPEN_DATA = "gid://shopify/Page/173418971430"
CHANGELOG = "gid://shopify/Page/173673316646"
LIGHTING = "gid://shopify/Page/173705429286"
DIST = os.path.join(ROOT, "dist")
APPLY = "--apply" in sys.argv

VER, NT, NR = "2.5.0", 28, 331
LEVELS = 496
VER_DOI = "10.5281/zenodo.25672388"
CONCEPT = "10.5281/zenodo.25243603"
DATE = "2026-12-27"
GH_RAW = "https://github.com/REEWII-hub/reewii-open-data/raw/main/data/%s"
PAGE_URL = "https://reewii.com/pages/%s"


def log(*a):
    print(*a)


def dump(name, text):
    io.open(os.path.join(DIST, name), "w", encoding="utf-8").write(text)


# ---------------------------------------------------------------- footer
def fix_footer():
    Q = """query($id: ID!, $n: [String!]!){ theme(id: $id){ files(filenames: $n){
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
    M = """mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId: $themeId, files: $files){
        upsertedThemeFiles { filename } userErrors { filename message } } }"""
    FILE = "layout/theme.liquid"
    cur = gql(Q, {"id": THEME, "n": [FILE]})["theme"]["files"]["nodes"][0]
    body = (cur.get("body") or {}).get("content") or ""
    import re
    found = [m.group(0) for m in re.finditer(r"All\s+\d+\s+sizing tables", body)]
    log("layout hits:", found)
    new = re.sub(r"All\s+\d+\s+sizing tables", "All %d sizing tables" % NT, body)
    if new == body:
        log("[footer] nothing to change")
        return
    if not APPLY:
        log("[footer] dry-run, %d chars -> %d" % (len(body), len(new)))
        dump("layout__theme__new.liquid", new)
        return
    r = gql(M, {"themeId": THEME, "files": [
        {"filename": FILE, "body": {"type": "TEXT", "value": new}}]})
    log("[footer] upsert:", r["themeFilesUpsert"])
    open(os.path.join(ROOT, "theme_snapshot", "pdp", "layout__theme.liquid"), "w",
         encoding="utf-8", newline="").write(new)


# --------------------------------------------------------------- catalog
CAT_ENTRIES = [
    {
        "key": "sectional-sofa-depth",
        "handle": "sectional-sofa-depth",
        "name": "Sectional sofa depth and room fit dataset",
        "description": (
            "Fourteen sectional setups — standard three seat, L-shaped, chaise and reclining — each with seat "
            "depth, back rest and the three gaps that decide whether it fits a room: wall gap, coffee-table gap "
            "and walkway, plus the room depth it needs and whether the combination passes. 14 rows, 21 columns."
        ),
    },
    {
        "key": "bunk-bed-clearance",
        "handle": "bunk-bed-clearance",
        "name": "Bunk bed clearance and guardrail dataset",
        "description": (
            "Fourteen bunk configurations — twin over twin, twin over full, loft and tall frames — with bunk gap, "
            "ceiling gap, guardrail height above the mattress, frame openings and ladder, checked against the "
            "federal bunk-bed rule so a buyer can see which combinations pass and which only fall short on "
            "comfort. 14 rows, 20 columns."
        ),
    },
    {
        "key": "outdoor-cover-size",
        "handle": "outdoor-cover-size",
        "name": "Outdoor furniture cover size dataset",
        "description": (
            "Sixteen furniture footprints — sofa, loveseat, chair, dining set, chaise and table — with the cover "
            "width, depth and drop matched to them, plus the slack band per side that keeps water from pooling "
            "and stops the cover splitting at the arms. 16 rows, 17 columns."
        ),
    },
]


def entry_for(e):
    csv_url = GH_RAW % (e["key"] + ".csv")
    json_url = GH_RAW % (e["key"] + ".json")
    return {
        "@type": "Dataset",
        "@id": PAGE_URL % e["handle"] + "#dataset",
        "name": e["name"],
        "description": e["description"],
        "url": PAGE_URL % e["handle"],
        "version": "1.0.0",
        "dateModified": DATE,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": "ReeWii", "url": "https://reewii.com"},
        "distribution": [
            {"@type": "DataDownload", "name": e["key"] + ".csv",
             "contentUrl": csv_url, "encodingFormat": "text/csv"},
            {"@type": "DataDownload", "name": e["key"] + ".json",
             "contentUrl": json_url, "encodingFormat": "application/json"},
        ],
    }


def fix_catalog():
    Q = """query($id: ID!){ page(id: $id){ metafields(first: 20){ nodes { key value } } } }"""
    nodes = gql(Q, {"id": OPEN_DATA})["page"]["metafields"]["nodes"]
    mf = {m["key"]: m["value"] for m in nodes}
    cat = json.loads(mf["catalog_json"])
    handles = set(e["url"].rsplit("/", 1)[-1] for e in cat["dataset"])
    log("[catalog] before:", len(cat["dataset"]), "entries")
    for e in CAT_ENTRIES:
        if e["handle"] in handles:
            log("  exists:", e["handle"])
        else:
            cat["dataset"].append(entry_for(e))
            log("  + appended:", e["handle"])
    cat["dateModified"] = DATE
    for d in cat.get("distribution") or []:
        if d.get("name", "").startswith("reewii-open-data-v"):
            log("  zip dist:", d["name"], "->", "reewii-open-data-v%s.zip" % VER)
            d["name"] = "reewii-open-data-v%s.zip" % VER
            d["contentUrl"] = ("https://github.com/REEWII-hub/reewii-open-data/"
                               "releases/download/v%s/reewii-open-data-v%s.zip" % (VER, VER))
    log("[catalog] after:", len(cat["dataset"]), "entries; dateModified", cat["dateModified"])
    dump("open-data-catalog-v250.json", json.dumps(cat, ensure_ascii=False, separators=(",", ":")))

    # FAQ 里还写着 24 datasets / 275 rows
    faq = json.loads(mf["faq_json"])
    for item in faq:
        if "24 datasets and 275 rows" in item["a"]:
            item["a"] = item["a"].replace(
                "24 datasets and 275 rows",
                "%d datasets and %d rows" % (NT, NR))
            log("  faq fixed:", item["q"])

    if not APPLY:
        log("[catalog] dry-run; 加 --apply 才写")
        return
    MS = """mutation($mf: [MetafieldsSetInput!]!){ metafieldsSet(metafields: $mf){
      metafields { id key } userErrors { field message code } } }"""
    ops = [
        {"ownerId": OPEN_DATA, "namespace": "custom", "key": "catalog_json", "type": "json",
         "value": json.dumps(cat, ensure_ascii=False, separators=(",", ":"))},
        {"ownerId": OPEN_DATA, "namespace": "custom", "key": "faq_json", "type": "json",
         "value": json.dumps(faq, ensure_ascii=False, separators=(",", ":"))},
    ]
    log("[catalog] set:", gql(MS, {"mf": ops}))


# ------------------------------------------------------------- changelog
CH_REPS = [
    ("Last checked 2026-12-20 \u00b7 Bundle release 2.4.0 \u00b7 CC BY 4.0",
     "Last checked %s \u00b7 Bundle release %s \u00b7 CC BY 4.0" % (DATE, VER)),
    ("release 2.4.0 (25 datasets, 287 rows, 2026-12-20)",
     "release %s (%d datasets, %d rows, %s)" % (VER, NT, NR, DATE)),
    ("in nine releases; two of them only added documentation, not rows. The version deposited with a DOI "
     "is 2.4.0 \u2014 same 25 datasets, same 287 rows.",
     "in ten releases; release 2.3.0 added documentation only, with no new rows. The version deposited "
     "with a DOI is %s \u2014 same %d datasets, same %d rows." % (VER, NT, NR)),
    ("25 datasets, 287 rows, 9 releases between 2026-12-15 and 2026-12-20, no rows withdrawn",
     "%d datasets, %d rows, 10 releases between 2026-12-15 and %s, no rows withdrawn" % (NT, NR, DATE)),
    ("<strong>Bundle release</strong> (2.4.0)", "<strong>Bundle release</strong> (%s)" % VER),
    ("<strong>DOI deposit</strong> (2.4.0) \u2014 the version that has a persistent identifier: same 25 "
     "datasets and 287 rows as the bundle. Version DOI <code>10.5281/zenodo.25448057</code>, concept DOI "
     "<code>10.5281/zenodo.25243603</code>. The previous deposit, 2.2.0, held 24 datasets and 275 rows; "
     "cite it only if you are quoting work done before 2026-12-20.",
     "<strong>DOI deposit</strong> (%s) \u2014 the version that has a persistent identifier: same %d "
     "datasets and %d rows as the bundle. Version DOI <code>%s</code>, concept DOI <code>%s</code>. "
     "The previous deposit, 2.4.0, held 25 datasets and 287 rows; cite it only if you are quoting work "
     "done before %s." % (VER, NT, NR, VER_DOI, CONCEPT, DATE)),
    ("which is why every page shows 1.0.0 even though the bundle is at 2.3.0.",
     "which is why every page shows 1.0.0 even though the bundle is at %s." % VER),
    ("25 datasets, 287 rows, version 2.4.0, CC BY 4.0. Version DOI for v2.4.0: "
     "<code>10.5281/zenodo.25448057</code>; v2.2.0 was <code>10.5281/zenodo.25290889</code>.",
     "%d datasets, %d rows, version %s, CC BY 4.0. Version DOI for v%s: <code>%s</code>; v2.4.0 was "
     "<code>10.5281/zenodo.25448057</code>, v2.2.0 was <code>10.5281/zenodo.25290889</code>."
     % (NT, NR, VER, VER, VER_DOI)),
    ("do not cite it for the 25-table set.", "do not cite it for the %d-table set." % NT),
    ("never figshare for the full 25.", "never figshare for the full %d." % NT),
    ("None logged as of 2026-12-20.", "None logged as of %s." % DATE),
]

NEW_ROW = """<tr>
<td><code>%s</code></td>
<td>%s</td>
<td>%d</td>
<td>%d</td>
<td>Three table families added: sectional sofa depth (14 rows), bunk bed clearance and guardrail (14 rows) and outdoor furniture cover size (16 rows), each row carrying the published manufacturer or retailer figure it came from. Existing 25 tables unchanged. Zenodo deposit republished as v%s, version DOI <code>%s</code>.</td>
</tr>
</table>""" % (VER, DATE, NT, NR, VER, VER_DOI)

ROW_ANCHOR = ("10.5281/zenodo.25448057</code>.</td>\n</tr>\n</table>")

CH_FAQ = [
    {"q": "What is the current release of the ReeWii open data?",
     "a": "Release %s \u2014 %d datasets, %d rows, published %s. The Zenodo deposit carries the same set "
          "under version DOI %s." % (VER, NT, NR, DATE, VER_DOI)},
    {"q": "How many releases has the bundle had, and where did it start?",
     "a": "Ten releases between 2026-12-15 and %s. Release 1.0.0 opened with four datasets and 54 rows: "
          "furniture clearances, mattress sizes, sofa room fit and dining table room fit." % DATE},
    {"q": "Which version of the data should be cited?",
     "a": "Cite %s for the %d-table set, using the concept DOI %s or the version DOI %s. The 2.4.0 "
          "deposit held 25 datasets and 287 rows and applies only to work done before %s."
          % (VER, NT, CONCEPT, VER_DOI, DATE)},
    {"q": "Do documentation-only releases change the data?",
     "a": "No. Release 2.3.0 added the static table explorer and a field dictionary without touching a "
          "row, so no dataset version moved and the bundle number stayed the same apart from the docs."},
    {"q": "Can a citation made against an earlier release still be used?",
     "a": "Yes. Row ids are stable across releases and a withdrawal deprecates a row instead of deleting "
          "it, so an older citation still resolves to the corrected row."},
]


def fix_changelog():
    Q = """query($id: ID!){ page(id: $id){ body metafields(first: 20){ nodes { key value } } } }"""
    d = gql(Q, {"id": CHANGELOG})["page"]
    body = d["body"] or ""
    mf = {m["key"]: m["value"] for m in d["metafields"]["nodes"]}
    new = body
    missed = []
    for old, rep in CH_REPS:
        if old not in new:
            missed.append(old[:70])
            continue
        new = new.replace(old, rep, 1)
    if ROW_ANCHOR in new:
        new = new.replace(ROW_ANCHOR, ROW_ANCHOR.replace("</table>", "") + NEW_ROW, 1)
    else:
        missed.append("ROW_ANCHOR")
    log("[changelog] missed:", missed)
    log("[changelog] len %d -> %d" % (len(body), len(new)))
    for probe in ("2.4.0", "25 datasets", "287 rows", "9 releases", "2026-12-20", "v%s" % VER):
        log("   residual %-10s %d" % (probe, new.count(probe)))
    dump("changelog-body-v250.html", new)
    if not APPLY:
        log("[changelog] dry-run; 加 --apply 才写")
        return
    PU = """mutation($id: ID!, $p: PageUpdateInput!){ pageUpdate(id: $id, page: $p){
      page { handle updatedAt } userErrors { field message } } }"""
    log("[changelog] body:", gql(PU, {"id": CHANGELOG, "p": {"body": new}})["pageUpdate"])
    MS = """mutation($mf: [MetafieldsSetInput!]!){ metafieldsSet(metafields: $mf){
      metafields { key } userErrors { field message code } } }"""
    log("[changelog] faq:", gql(MS, {"mf": [
        {"ownerId": CHANGELOG, "namespace": "custom", "key": "faq_json", "type": "json",
         "value": json.dumps(CH_FAQ, ensure_ascii=False, separators=(",", ":"))}]}))


# --------------------------------------------------------------- lighting
def fix_lighting():
    Q = """query($id: ID!){ page(id: $id){ metafields(first: 20){ nodes { key value } } } }"""
    nodes = gql(Q, {"id": LIGHTING})["page"]["metafields"]["nodes"]
    faq = json.loads({m["key"]: m["value"] for m in nodes}["faq_json"])
    for item in faq:
        a = item["a"]
        if "v2.4.0" in a or "25 tables" in a:
            item["a"] = (a
                         .replace("ReeWii Open Data v2.4.0", "ReeWii Open Data v%s" % VER)
                         .replace("(25 tables, 287 rows)", "(%d tables, %d rows)" % (NT, NR))
                         .replace("concept DOI 10.5281/zenodo.25243603 \u2014 cite that DOI",
                                  "concept DOI %s, version DOI %s \u2014 cite the version DOI"
                                  % (CONCEPT, VER_DOI)))
            log("[lighting] faq fixed:", item["q"])
            log("   ->", item["a"][-200:])
    if not APPLY:
        log("[lighting] dry-run")
        return
    MS = """mutation($mf: [MetafieldsSetInput!]!){ metafieldsSet(metafields: $mf){
      metafields { key } userErrors { field message code } } }"""
    log("[lighting] set:", gql(MS, {"mf": [
        {"ownerId": LIGHTING, "namespace": "custom", "key": "faq_json", "type": "json",
         "value": json.dumps(faq, ensure_ascii=False, separators=(",", ":"))}]}))


PARTS = {"footer": fix_footer, "catalog": fix_catalog,
         "changelog": fix_changelog, "lighting": fix_lighting}

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "all"
    picks = list(PARTS) if which == "all" else [which]
    for p in picks:
        log("\n=== %s ===" % p)
        PARTS[p]()
