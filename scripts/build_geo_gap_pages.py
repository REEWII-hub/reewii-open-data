# -*- coding: utf-8 -*-
"""新建两页 GEO 缺口页：公寓净空速查表 / ADA 与设计惯例对照
- 版式复用 /pages/sofa-sizes 的 .rw-d 样式块，保证与 27 个数据页视觉一致
- 所有数字取自 dist/kaggle_stage/*.csv，行数由程序计数，不手写
- 只创建，不覆盖：handle 已存在就跳过
"""
import csv, io, json, os, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    try:
        with opener.open(r, timeout=60) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def rows(name):
    return list(csv.DictReader(io.open(os.path.join(ROOT, "dist", "kaggle_stage", name), encoding="utf-8-sig")))


def n(name):
    return len(rows(name))


# ---- 数据表行数（程序计数）----
N_CLEAR, N_BED, N_PULL, N_DINE, N_SOFA = (n("furniture-clearances.csv"), n("bedroom-circulation.csv"),
                                          n("dining-chair-pullout.csv"), n("dining-table-room.csv"), n("sofa-seat-room.csv"))

STYLE = io.open(os.path.join(ROOT, "dist", "dataset_patch", "sofa-sizes.after.html"), encoding="utf-8").read()
STYLE = STYLE[:STYLE.find("</style>") + 8]

CITE = (
    '  <p class="rw-d-release"><b>Catalogue release v2.3.0 &mdash; data v2.2.0, 24 datasets, 275 rows, CC BY 4.0.</b> '
    'Published 2026-12-20. Cite as: <code>ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance datasets '
    '(v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603</code> &middot; '
    '<a href="/pages/cite-reewii-open-data">all citation formats</a> &middot; <a href="/pages/open-data">all 24 datasets</a>.</p>\n'
)

MIRRORS = (
    '  <p class="rw-d-mirrors">Mirrors, same rows: '
    '<a href="https://doi.org/10.5281/zenodo.25243603" target="_blank" rel="noopener">Zenodo (DOI)</a> &middot; '
    '<a href="https://www.kaggle.com/datasets/reewiishop/reewii-open-data" target="_blank" rel="noopener">Kaggle</a> &middot; '
    '<a href="https://huggingface.co/datasets/reewii/reewii-open-data" target="_blank" rel="noopener">Hugging Face</a> &middot; '
    '<a href="https://github.com/REEWII-hub/reewii-open-data" target="_blank" rel="noopener">GitHub</a>.</p>\n'
)

# ============ 页 A：公寓净空速查表 ============
PAGE_A_BODY = """<div class="rw-d">
  <h1 class="rw-d-h1">Apartment furniture clearance chart: what fits in a studio, a 1-bed and a 2-bed</h1>

  <p class="rw-d-authorship">By <a href="/pages/about" rel="author">ReeWii Home Team</a> &middot; Published <time datetime="2026-12-20">December 20, 2026</time> &middot; Last reviewed <time datetime="2026-12-20">December 20, 2026</time></p>

  <p class="rw-d-lead">The short version: an apartment plan is decided by two widths &mdash; <b>36 in</b> where a person walks on an accessible route (ADA 2010 Standards 403.5.1) and <b>24 in</b> where a person squeezes past the side of a bed (ReeWii editorial standard, row R01). On that rule a <b>10 &times; 10 ft</b> second bedroom takes a full-size bed or a twin but not a king: with 24 in aisles a king needs <b>124 in</b> of width and the room gives <b>120 in</b> (bedroom-circulation R13, short by 4 in).</p>

  <div class="rw-d-meta">
    <span>Units <b>inches</b> unless stated, cm in brackets</span>
    <span>Catalogue <b>v2.3.0</b> &middot; data <b>v2.2.0</b></span>
    <span>Last verified <b>2026-12-20</b></span>
    <span>License <b>CC BY 4.0</b></span>
  </div>
""" + CITE + """
  <div class="rw-d-kpis">
    <div class="rw-d-kpi"><span class="rw-d-kpi__n">36<span class="rw-d-kpi__u">in</span></span><span class="rw-d-kpi__t">Walkable route</span><span class="rw-d-kpi__s">ADA 403.5.1, continuous</span></div>
    <div class="rw-d-kpi"><span class="rw-d-kpi__n">24<span class="rw-d-kpi__u">in</span></span><span class="rw-d-kpi__t">Minimum squeeze past a bed</span><span class="rw-d-kpi__s">30 in to turn around</span></div>
    <div class="rw-d-kpi"><span class="rw-d-kpi__n">132<span class="rw-d-kpi__u">in</span></span><span class="rw-d-kpi__t">Width for a queen, 36 in both sides</span><span class="rw-d-kpi__s">A 10 &times; 10 room has 120 in</span></div>
    <div class="rw-d-kpi"><span class="rw-d-kpi__n">96<span class="rw-d-kpi__u">in</span></span><span class="rw-d-kpi__t">Wall for a 3-seat sofa</span><span class="rw-d-kpi__s">84 in sofa + 6 in each end</span></div>
  </div>

  <h2 id="rules">The clearances that decide whether a plan works</h2>
  <p>Every row below is a published row in <a href="/pages/furniture-clearances">furniture-clearances</a> (""" + str(N_CLEAR) + """ rows, v2.2.0). &ldquo;Min&rdquo; is the number below which the room stops working; &ldquo;Plan for&rdquo; is the number to draw.</p>
  <div class="rw-d-tablewrap">
    <table class="rw-d-tbl">
      <thead><tr><th>Rule</th><th>Where it applies</th><th>Min</th><th>Plan for</th><th>Type</th><th>Row</th></tr></thead>
      <tbody>
        <tr><td>Accessible route</td><td>Continuous indoor path between furniture, doorways and seating</td><td>36 in</td><td>36 in</td><td>Code</td><td>C01</td></tr>
        <tr><td>Clear floor space</td><td>One wheelchair position beside a seat or fixture</td><td>30 &times; 48 in</td><td>30 &times; 48 in</td><td>Code</td><td>C04 / C05</td></tr>
        <tr><td>Bed side aisle</td><td>Both sides of a bed where you get in and out</td><td>24 in</td><td>30 in</td><td>Guideline</td><td>R01</td></tr>
        <tr><td>Bed foot clearance</td><td>Foot rail to the nearest obstruction</td><td>18 in</td><td>24 in</td><td>Guideline</td><td>R02</td></tr>
        <tr><td>Sofa to coffee table</td><td>Sofa front edge to table edge</td><td>14 in</td><td>18 in</td><td>Guideline</td><td>R03</td></tr>
        <tr><td>Dining chair pull-out</td><td>Behind each seat when the chair is pushed back</td><td>30 in</td><td>36 in</td><td>Guideline</td><td>R04</td></tr>
        <tr><td>Dining traffic side</td><td>Table side used to walk past seated guests</td><td>36 in</td><td>36 in</td><td>Guideline</td><td>R05</td></tr>
        <tr><td>Dresser drawer</td><td>In front of a dresser with drawers</td><td>24 in</td><td>30 in</td><td>Guideline</td><td>R10</td></tr>
        <tr><td>Desk chair</td><td>Behind a desk or home-office chair</td><td>30 in</td><td>36 in</td><td>Guideline</td><td>R12</td></tr>
        <tr><td>Closet doors</td><td>Front of sliding or hinged closet doors</td><td>24 in</td><td>30 in</td><td>Guideline</td><td>R13</td></tr>
        <tr><td>Wardrobe door swing</td><td>Hinged wardrobe doors in a bedroom</td><td>30 in</td><td>36 in</td><td>Guideline</td><td>R07</td></tr>
      </tbody>
    </table>
  </div>

  <h2 id="beds">By room size: the largest bed that still leaves a 24 in aisle</h2>
  <p>These are not rules of thumb. Each line is a row of <a href="/pages/bedroom-circulation">bedroom-circulation</a> (""" + str(N_BED) + """ rows), where room width and length are compared against mattress plus aisles and the leftover is printed as &ldquo;slack&rdquo;.</p>
  <div class="rw-d-tablewrap">
    <table class="rw-d-tbl">
      <thead><tr><th>Room</th><th>Size</th><th>Largest bed at 24 in aisles</th><th>Needs (W &times; L)</th><th>Slack</th><th>Row</th></tr></thead>
      <tbody>
        <tr><td>Studio, single room</td><td>10 &times; 10 ft</td><td>Full</td><td>102 &times; 99 in</td><td>18 / 21 in</td><td>R15</td></tr>
        <tr><td>Studio, single room</td><td>10 &times; 10 ft</td><td>Twin</td><td>86 &times; 99 in</td><td>34 / 21 in</td><td>R09</td></tr>
        <tr><td>1-bed bedroom</td><td>12 &times; 12 ft</td><td>Queen</td><td>108 &times; 104 in</td><td>36 / 40 in</td><td>R11</td></tr>
        <tr><td>2-bed primary</td><td>12 &times; 14 ft</td><td>King</td><td>124 &times; 104 in</td><td>20 / 64 in</td><td>R12</td></tr>
        <tr><td>2-bed second room</td><td>10 &times; 10 ft</td><td>Full (king does not fit)</td><td>124 &times; 104 in</td><td>&minus;4 / 16 in</td><td>R13</td></tr>
        <tr><td>Any room, accessible route</td><td>10 &times; 10 ft</td><td>Queen fails at 36 in aisles</td><td>132 &times; 116 in</td><td>&minus;12 / 4 in</td><td>R14</td></tr>
      </tbody>
    </table>
  </div>
  <p>Read R14 before you promise a bedroom will be wheelchair-usable: a queen with a 36 in route on both sides needs 132 &times; 116 in, which is 11 ft by 9 ft 8 in &mdash; bigger than most second bedrooms in a 1,000 sq ft apartment.</p>

  <h2 id="living">Living and dining in the same apartment</h2>
  <p>A 3-seat sofa is 84 in wide (<a href="/pages/sofa-sizes">sofa-seat-room</a>, """ + str(N_SOFA) + """ rows, S03) and needs 96 in of wall once 6 in clear at each end is counted; the same row asks 36 in of walkway in front, so the floor depth is 74 in, or 110 in where a coffee table goes in. An apartment sofa (S02) is 74 in wide and buys you 10 in of wall back.</p>
  <p>For the table, <a href="/pages/dining-table-sizes">dining-table-room</a> (""" + str(N_DINE) + """ rows) sizes the room, not the table: a 48 in round seats 4 and needs 120 in of room length at a 36 in pull-out and a 44 in walkway (D03), and a 60 &times; 36 in rectangle seats 6 in 132 in (D08). Where seating and passing share one run of floor, the pull-out rule bites: <a href="/pages/dining-chair-pullout">dining-chair-pullout</a> (""" + str(N_PULL) + """ rows) shows 42 in from table edge to wall leaves a tight seat and is still 18 in short of the 60 in that lets someone walk behind (P05 vs P09).</p>

  <h2 id="wrong">Four numbers people get wrong in apartments</h2>
  <ul>
    <li><b>24 in is a squeeze, not a plan.</b> It is the minimum in which a person can get in and out of bed. Draw 30 in and the room still reads as a bedroom when the bed is made (R01).</li>
    <li><b>Bed foot clearance is part of the room length.</b> 18 in minimum, 24 in to plan; a queen is 80 in long, so the room needs 104 in before any dresser (R02, R11).</li>
    <li><b>A dresser and a bed want the same 30 in.</b> If the dresser sits opposite the bed foot you need 30 + 24 in on top of the mattress (R10, R02).</li>
    <li><b>A doorway is not a route.</b> Interior openings are commonly 30 in while the accessible route inside is 36 in (C02, C01); a sofa that clears the door can still stop dead in the hallway.</li>
  </ul>

  <h2 id="faq">Questions people ask</h2>
  <div class="rw-d-faq">
    <details class="rw-d-faq__item" open>
      <summary class="rw-d-faq__q">What is the minimum aisle beside a bed in an apartment?</summary>
      <div class="rw-d-faq__a"><p>24 in to get in and out, 30 in to plan for. If the room has to be usable on an accessible route, the number is 36 in, and then a queen needs 132 &times; 116 in of room (row R03) &mdash; which a 10 &times; 10 ft room cannot give: it is 12 in short on width (R14).</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">Can a king bed fit in a 10 &times; 10 ft bedroom?</summary>
      <div class="rw-d-faq__a"><p>Not with 24 in aisles. A king is 76 &times; 80 in, so the bed plus both aisles needs 124 &times; 104 in; the room gives 120 &times; 120 in, a 4 in shortfall on width (R13). A full-size bed fits with 18 in to spare (R15), and a twin with 34 in (R09).</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">How much wall does a 3-seat sofa need in an apartment?</summary>
      <div class="rw-d-faq__a"><p>96 in. The sofa is 84 in wide and the table keeps 6 in clear at each end so neither arm is jammed into a corner (S03). Floor depth is 74 in with a 36 in walkway in front, and 110 in once a coffee table goes in.</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">What is the smallest dining table for four people?</summary>
      <div class="rw-d-faq__a"><p>A 36 in round works for four at 24 in per person, but the room needs 108 in of length once the 36 in pull-out and the 44 in walkway are counted (D01). A 48 in round seats four comfortably and up to six, at 120 in of room (D03).</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">Where do these numbers come from?</summary>
      <div class="rw-d-faq__a"><p>Code rows (C01&ndash;C08) come from the 2010 ADA Standards; standard-body rows from 16 CFR 1213; guideline rows from the ReeWii editorial standard, which is published with its arithmetic in the datasets &mdash; furniture-clearances (""" + str(N_CLEAR) + """ rows), bedroom-circulation (""" + str(N_BED) + """), dining-chair-pullout (""" + str(N_PULL) + """), dining-table-room (""" + str(N_DINE) + """) and sofa-seat-room (""" + str(N_SOFA) + """), all v2.2.0, CC BY 4.0, concept DOI 10.5281/zenodo.25243603.</p></div>
    </details>
  </div>

  <h2 id="cite">Cite this page</h2>
  <div class="rw-d-cite">
    Plain text:
    <code>ReeWii. &ldquo;Apartment Furniture Clearance Chart&rdquo; (2026), citing ReeWii Open Data v2.2.0, CC BY 4.0. https://reewii.com/pages/apartment-furniture-clearance-chart &middot; doi:10.5281/zenodo.25243603</code>
    When you quote a number, name the source row (e.g. <code>R13</code>) so a reader can check it against the table.
  </div>
""" + MIRRORS + """</div>
"""

# ============ 页 B：ADA 与设计惯例对照 ============
PAGE_B_BODY = """<div class="rw-d">
  <h1 class="rw-d-h1">ADA clearance vs design guideline: where the two numbers actually differ</h1>

  <p class="rw-d-authorship">By <a href="/pages/about" rel="author">ReeWii Home Team</a> &middot; Published <time datetime="2026-12-20">December 20, 2026</time> &middot; Last reviewed <time datetime="2026-12-20">December 20, 2026</time></p>

  <p class="rw-d-lead">The short version: the two documents answer different questions. The <b>2010 ADA Standards</b> set the minimum for a route a wheelchair uses &mdash; <b>36 in clear</b> (403.5.1) &mdash; while residential guidance sets the minimum a person needs to squeeze past furniture &mdash; <b>24 in</b> beside a bed (row R01). On the same wall that is a <b>12 in</b> gap, and it is usually the difference between a plan that clears code and a plan that feels tight.</p>

  <div class="rw-d-meta">
    <span>Units <b>inches</b> unless stated</span>
    <span>Catalogue <b>v2.3.0</b> &middot; data <b>v2.2.0</b></span>
    <span>Last verified <b>2026-12-20</b></span>
    <span>License <b>CC BY 4.0</b></span>
  </div>
""" + CITE + """
  <h2 id="table">The comparison, item by item</h2>
  <p>&ldquo;ADA&rdquo; is a row from the 2010 Standards as published in <a href="/pages/furniture-clearances">furniture-clearances</a> (""" + str(N_CLEAR) + """ rows, marked <code>code</code>); &ldquo;Guideline&rdquo; is the ReeWii editorial standard row in the same table (marked <code>reewii_standard</code>). Nothing in the right column is a legal requirement.</p>
  <div class="rw-d-tablewrap">
    <table class="rw-d-tbl">
      <thead><tr><th>Item</th><th>ADA 2010 Standards</th><th>Residential guideline</th><th>Gap</th><th>Rows</th></tr></thead>
      <tbody>
        <tr><td>Circulation route</td><td>36 in clear, continuous (403.5.1)</td><td>24 in minimum past a bed, 30 in to plan</td><td>12 in on the minimum</td><td>C01 / R01</td></tr>
        <tr><td>Clear floor at a fixture</td><td>30 &times; 48 in (305.3)</td><td>24 in wide aisle beside a bed</td><td>6 in narrower than the code rectangle</td><td>C04&ndash;C05 / R01</td></tr>
        <tr><td>Wheelchair turning space</td><td>60 in diameter (304.3.1)</td><td>no equivalent; the smallest figure published here is the 24 in passage</td><td>no guideline number</td><td>C03 / R01</td></tr>
        <tr><td>Doorway on a route</td><td>32 in clear (404.2.3)</td><td>interior openings commonly 30 in</td><td>2 in</td><td>C02</td></tr>
        <tr><td>Wall-mounted object</td><td>4 in max protrusion, 27&ndash;80 in above floor (307.2)</td><td>none</td><td>code only</td><td>C07</td></tr>
        <tr><td>Dining: passing behind a seat</td><td>36 in route (305.3, applied)</td><td>30 in pull-out + 44 in service aisle</td><td>guideline is 8 in stricter on the aisle</td><td>R04 / D01</td></tr>
        <tr><td>Dining: table edge to wall</td><td>36 in route (305.3)</td><td>60 in where seating and passing share one run; 42 in is a tight seat, 18 in short</td><td>up to 24 in</td><td>P05 / P09</td></tr>
        <tr><td>Dining or work surface height</td><td>28&ndash;34 in (902.3)</td><td>36 in standard kitchen counter</td><td>2 in above the code maximum</td><td>C06 / B01</td></tr>
        <tr><td>Seated reach</td><td>48 in max (308.2.1)</td><td>nightstand top within 2 in of the mattress top</td><td>not comparable</td><td>C08 / R06</td></tr>
      </tbody>
    </table>
  </div>

  <h2 id="why">Why the gap exists</h2>
  <p>ADA numbers come from a wheelchair envelope: 30 &times; 48 in for a parked chair (305.3), 60 in to turn it (304.3.1), 36 in to move it (403.5.1). Guideline numbers come from able-bodied circulation: how far back a dining chair travels before you can stand up (30 in, R04), how wide a gap a person sidesteps through beside a bed (24 in, R01), how much floor a person needs to carry plates behind seated guests (44 in, dining-table-room <code>walkway_behind_in</code>).</p>
  <p>The two only collide in small rooms, where you are forced to pick one. A 10 &times; 10 ft bedroom is the clearest case: at 24 in aisles a queen fits with 12 in to spare (R11), at 36 in aisles the same bed needs 132 &times; 116 in and fails by 12 in (R14). Same room, same bed, different rule.</p>

  <h2 id="picking">Which number to use</h2>
  <ul>
    <li><b>If the room is on an accessible route</b>, use 36 in and accept the room size it forces: a queen then needs 132 &times; 116 in (R03).</li>
    <li><b>If it is not</b>, 24 in is the minimum and 30 in is the number to draw, because 24 in is the width in which you cannot put on socks (R01).</li>
    <li><b>Dining is where the guideline is stricter than the code</b>: 44 in of service aisle beats a 36 in route, and 60 in beats everything where seating and walking share one run (P09).</li>
    <li><b>Kitchen counters are the one place the code is stricter on height</b>: 36 in is the residential standard and 2 in above the 34 in maximum for an accessible work surface (B01, C06).</li>
  </ul>

  <h2 id="faq">Questions people ask</h2>
  <div class="rw-d-faq">
    <details class="rw-d-faq__item" open>
      <summary class="rw-d-faq__q">Does my apartment have to meet ADA?</summary>
      <div class="rw-d-faq__a"><p>The 2010 Standards govern public accommodations and commercial facilities, and their 36 in route is the number that gets quoted for housing too. A private apartment interior is not an ADA inspection target; what you inherit is the building's accessible route and the 36 in figure your landlord or inspector will quote. Use it as the design benchmark, then check your local code, which can be stricter.</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">Why 24 in beside a bed when ADA says 36 in?</summary>
      <div class="rw-d-faq__a"><p>Because they measure different things. 36 in is the width a wheelchair needs to travel (403.5.1); 24 in is the width a person needs to stand beside a bed and turn (R01). Where the bedroom itself is on an accessible route, the 36 in number wins and the room grows: a queen then needs 132 &times; 116 in (R03, R14).</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">Which is stricter for a dining room, ADA or the guideline?</summary>
      <div class="rw-d-faq__a"><p>Both, in different places. On seating, ADA is stricter: a 36 in route behind a seated diner against a 30 in chair pull-out (R04 vs 305.3). On service, the guideline is stricter: 44 in of aisle for carrying plates against a 36 in route (D01 <code>walkway_behind_in</code>). Where table edge to wall must serve both seating and passing, the published figure is 60 in (P09).</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">Is a 36 in kitchen counter ADA compliant?</summary>
      <div class="rw-d-faq__a"><p>No. An accessible dining or work surface is capped at 34 in (902.3, row C06), so a standard 36 in counter is 2 in over (bar-stool-height B01). That is why an accessible kitchen usually has one lowered section rather than a lower whole counter.</p></div>
    </details>
    <details class="rw-d-faq__item">
      <summary class="rw-d-faq__q">When does the 60 in turning circle actually matter?</summary>
      <div class="rw-d-faq__a"><p>In rooms where someone has to turn a wheelchair around: a bathroom, a kitchen, the foot of a bed. A queen plus a 36 in route on both sides already consumes 132 &times; 116 in (R03), so in a bedroom under about 11 &times; 10 ft something has to give: either the aisle narrows to 24 in or the turning circle is not there.</p></div>
    </details>
  </div>

  <h2 id="cite">Cite this page</h2>
  <div class="rw-d-cite">
    Plain text:
    <code>ReeWii. &ldquo;ADA Clearance vs Design Guideline&rdquo; (2026), citing ReeWii Open Data v2.2.0, CC BY 4.0. https://reewii.com/pages/ada-vs-design-guideline-clearance &middot; doi:10.5281/zenodo.25243603</code>
    ADA row ids (C01&ndash;C08) point back to the 2010 Standards section numbers in the <code>source_ref</code> column of furniture-clearances.
  </div>
""" + MIRRORS + """</div>
"""

PAGES = [
    ("Apartment Furniture Clearance Chart: Studio, 1-Bed and 2-Bed", "apartment-furniture-clearance-chart", PAGE_A_BODY),
    ("ADA Clearance vs Design Guideline: Where the Numbers Differ", "ada-vs-design-guideline-clearance", PAGE_B_BODY),
]

st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

os.makedirs(os.path.join(ROOT, "dist", "gap_pages"), exist_ok=True)
for title, handle, html in PAGES:
    open(os.path.join(ROOT, "dist", "gap_pages", handle + ".html"), "w", encoding="utf-8", newline="").write(html)
    st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages.json?handle={handle}&fields=id,handle,title", headers=H)
    exist = json.loads(body).get("pages", [])
    if exist:
        print("SKIP exists:", handle, exist[0]["id"])
        continue
    payload = {"page": {"title": title, "handle": handle, "body_html": html, "published": True}}
    st, body = req("POST", f"https://{SHOP}/admin/api/{VER}/pages.json", payload, H)
    print(st, handle, body[:220] if st >= 300 else json.loads(body)["page"]["id"], "len", len(html))
