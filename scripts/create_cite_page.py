# -*- coding: utf-8 -*-
"""Create /pages/cite-reewii-open-data and link it from /pages/open-data."""
import io, json, re, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


pages = json.load(io.open(BASE + r"\dist\pages_index.json", encoding="utf-8"))
data_pages = [p for p in pages if p["tpl"] == "furniture-data"]
data_pages.sort(key=lambda p: p["title"])
print("dataset pages:", len(data_pages))

rows = ""
bib = ""
for p in data_pages:
    t = p["title"]
    if t.startswith("ReeWii "):
        t = t[len("ReeWii "):]
    url = "https://reewii.com/pages/" + p["handle"]
    plain_cite = "ReeWii. \"%s,\" v1.0.0 (2026-12-15). %s" % (t, url)
    key = "reewii-" + p["handle"]
    rows += ("<tr><td><a href=\"%s\">%s</a></td><td><code>%s</code></td></tr>\n"
             % (url, t, plain_cite))
    if p["handle"] in ("mattress-sizes", "closet-depth-sizes", "furniture-clearance-dimensions"):
        bib += ("@misc{%s,\n  author       = {{ReeWii}},\n  title        = {{%s}},\n"
                "  year         = {2026},\n  version      = {1.0.0},\n  url          = {%s},\n"
                "  note         = {CC BY 4.0. Last verified 2026-12-15.}\n}\n\n"
                % (key, t, url))

CSS = """<style>
.ct{--line:#e6e2db;--ink:#1c1c1c;--mute:#6b6b6b;--acc:#9B4E2E;max-width:1000px;margin:0 auto;padding:0 clamp(16px,3vw,32px);color:var(--ink);line-height:1.7}
.ct h1{font-size:clamp(1.6rem,3vw,2.1rem);line-height:1.2;letter-spacing:-.02em;margin:0 0 14px;font-weight:700}
.ct h2{font-size:1.3rem;margin:2.2rem 0 .7rem;letter-spacing:-.01em}
.ct h3{font-size:1.02rem;margin:1.5rem 0 .4rem}
.ct p{margin:0 0 1rem;max-width:80ch}
.ct ul,.ct ol{margin:0 0 1rem;padding-left:1.25rem;max-width:80ch}
.ct li{margin:.35rem 0}
.ct table{width:100%;border-collapse:collapse;margin:1rem 0 1.4rem;font-size:.92rem}
.ct th,.ct td{border-top:1px solid var(--line);padding:.55rem .5rem;text-align:left;vertical-align:top}
.ct th{font-weight:600;color:var(--mute);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}
.ct code{font-size:.85em;background:#f6f3ee;padding:1px 4px;border-radius:2px}
.ct pre{background:#faf8f4;border:1px solid var(--line);border-radius:4px;padding:14px 16px;overflow-x:auto;font-size:.85rem;line-height:1.55;margin:0 0 1.2rem}
.ct pre code{background:none;padding:0}
.ct .lead{font-size:1.06rem;margin-bottom:1.1rem}
.ct .meta{font-size:.84rem;color:var(--mute);margin:.2rem 0 1.2rem}
.ct .box{border-left:3px solid var(--acc);background:#faf8f4;padding:14px 16px;margin:1rem 0 1.4rem}
.ct .box p:last-child{margin-bottom:0}
</style>
"""

BODY = CSS + """<div class="ct">
<h1>Cite the ReeWii Open Data</h1>
<p class="meta">Published 2026-12-20 &middot; Applies to version 1.0.0 of every dataset &middot; License CC BY 4.0</p>

<p class="lead"><strong>Short version:</strong> every ReeWii dataset is free to quote under CC BY 4.0. Name the dataset, the version, the verification date and the page URL. When you quote a single number, also name the row id (for example <code>M04</code> or <code>C12</code>) &mdash; row ids are stable across versions, so the claim stays checkable.</p>

<div class="box">
<p><strong>The claim:</strong> ReeWii publishes 24 furniture dimension and clearance datasets, 275 rows, each row carrying a stable id and a named source. Free for any use under CC BY 4.0, served as CSV and JSON from a public repository <em>and</em> rendered as a readable page. Maintained by the ReeWii research desk; the catalog page shows the current verification date.</p>
</div>

<h2>Cite this page in one line</h2>
<pre><code>ReeWii. "ReeWii Open Data: furniture dimension datasets," v1.0.0 (2026-12-15). https://reewii.com/pages/open-data</code></pre>

<h2>Cite a single dataset</h2>
<table>
<tr><th>Dataset</th><th>Plain-text citation</th></tr>
""" + rows + """</table>

<h2>BibTeX</h2>
<p>Keys follow <code>reewii-&lt;page-handle&gt;</code>, so every dataset has a predictable key. Three examples:</p>
<pre><code>""" + bib.replace("<", "&lt;").replace(">", "&gt;") + """</code></pre>
<p>For any other dataset, swap the title, the URL and the key &mdash; the year, version and note stay the same until the next release.</p>

<h2>APA, MLA, Chicago</h2>
<h3>APA 7</h3>
<pre><code>ReeWii. (2026). ReeWii mattress size &amp; room fit dataset (Version 1.0.0) [Data set]. https://reewii.com/pages/mattress-sizes</code></pre>
<h3>MLA 9</h3>
<pre><code>ReeWii. "ReeWii Mattress Size &amp; Room Fit Dataset." ReeWii Open Data, version 1.0.0, 15 Dec. 2026, reewii.com/pages/mattress-sizes.</code></pre>
<h3>Chicago 17 (notes and bibliography)</h3>
<pre><code>ReeWii. "ReeWii Mattress Size &amp; Room Fit Dataset." Version 1.0.0. ReeWii Open Data, December 15, 2026. https://reewii.com/pages/mattress-sizes.</code></pre>

<h2>What to include, and what not to claim</h2>
<ul>
<li><strong>Version and date.</strong> Numbers move between versions. Quote the version you actually read, plus the "last verified" date printed on the page.</li>
<li><strong>Units.</strong> Inches unless a column says cm. Centimetres are conversions at 2.54 and rounded &mdash; not separate measurements.</li>
<li><strong>Editorial constants.</strong> Walkway widths, chair pull-outs and edge allowances are labelled editorial on the pages, not building code. Do not present them as regulation.</li>
<li><strong>Two seat counts.</strong> Dining tables report <code>seats</code> (comfortable, 24 in of edge each) and <code>seats_max</code> (the squeeze count). Quote <code>seats_max</code> only as a maximum.</li>
<li><strong>No invented rows.</strong> If a size is not in the file, say it is not published rather than estimating from another chart.</li>
</ul>

<h2>Permanent identifiers and mirrors</h2>
<p>These are the identifiers ReeWii publishes for this release. Any of them resolves to the same data:</p>
<ul>
<li>Repository, all files and full history: <a href="https://github.com/REEWII-hub/reewii-open-data">github.com/REEWII-hub/reewii-open-data</a></li>
<li>Zenodo record: <a href="https://zenodo.org/records/25243603">zenodo.org/records/25243603</a></li>
<li>figshare DOI: <a href="https://doi.org/10.6084/m9.figshare.35336998">10.6084/m9.figshare.35336998</a></li>
<li>Harvard Dataverse DOI: <a href="https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5">doi:10.7910/DVN/QESCI5</a></li>
<li>Python package: <a href="https://pypi.org/project/reewii-open-data/">pypi.org/project/reewii-open-data</a></li>
<li>Catalog with every dataset, row count and download: <a href="https://reewii.com/pages/open-data">reewii.com/pages/open-data</a></li>
</ul>

<h2>Machine-readable entry points</h2>
<ul>
<li><a href="https://reewii.com/llms.txt">/llms.txt</a> &mdash; agent-facing summary of the store and the datasets, including one-line answers per dataset.</li>
<li><a href="https://reewii.com/agents.md">/agents.md</a> &mdash; crawling and quoting rules for automated agents.</li>
<li>CSV and JSON for every dataset are linked from each dataset page and from the GitHub repository.</li>
</ul>

<h2>Corrections</h2>
<p>If a published number is wrong, say which dataset and which row id. Corrections are logged with the verification date rather than silently edited, so a citation made against an earlier version stays traceable.</p>
</div>"""

CHK = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle title } } }"""
existing = gql(CHK, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
existing = [n for n in existing if n["handle"] == "cite-reewii-open-data"]

CREATE = """mutation($page:PageCreateInput!){ pageCreate(page:$page){
  page{ id handle title } userErrors{ field message } } }"""
if existing:
    pid = existing[0]["id"]
    UP = """mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){
      page{ id handle } userErrors{ field message } } }"""
    r = gql(UP, {"id": pid, "page": {"body": BODY, "isPublished": True}})
    ue = r["data"]["pageUpdate"]["userErrors"]
    print("update existing page:", ue if ue else "OK")
else:
    r = gql(CREATE, {"page": {"title": "Cite the ReeWii Open Data",
                              "handle": "cite-reewii-open-data",
                              "body": BODY, "isPublished": True}})
    ue = r["data"]["pageCreate"]["userErrors"]
    print("create page:", ue if ue else "OK -> " + json.dumps(r["data"]["pageCreate"]["page"]))
    pid = r["data"]["pageCreate"]["page"]["id"] if not ue else None

    if pid:
        SEO_MUT = """mutation($metafields:[MetafieldsSetInput!]!){
          metafieldsSet(metafields:$metafields){ userErrors{ field message } } }"""
        seo = gql(SEO_MUT, {"metafields": [
            {"ownerId": pid, "namespace": "global", "key": "title_tag",
             "type": "single_line_text_field", "value": "Cite the ReeWii Open Data | ReeWii"},
            {"ownerId": pid, "namespace": "global", "key": "description_tag",
             "type": "single_line_text_field",
             "value": ("How to cite ReeWii's furniture dimension datasets: plain text, BibTeX, APA, "
                       "MLA and Chicago, stable row ids, version 1.0.0, CC BY 4.0.")},
        ]})
        print("seo metafields:", seo["data"]["metafieldsSet"]["userErrors"] or "OK")

time.sleep(1)
back = gql(CHK, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
print("readback:", back, "| body chars:", len(BODY))
io.open(BASE + r"\dist\cite_page.html", "w", encoding="utf-8").write(BODY)
