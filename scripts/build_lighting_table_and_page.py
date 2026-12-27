# -*- coding: utf-8 -*-
"""建照明安装尺寸表（lighting-placement）+ 站内数据页 /pages/lighting-placement。
说明：这张表不是 Zenodo 存款里的 24 张表之一，数值全部来自公开发布的安装指引（厂商/照明品牌/家居媒体），
每行带 publisher 与 URL，可逐个复核。页面明确写"引自公开指引，非 ReeWii 自建测量"。
"""
import io, json, urllib.parse, urllib.request

ROWS = [
    # id, context, fixture, ref_surface, surface_h, bottom_min, bottom_max, floor_min, floor_max,
    # spacing_center, end_offset, step_per_ft, source_ref, source_url
    ("L01", "Kitchen island pendant", "pendant", "countertop", 36, 30, 36, 66, 72, "26-30", 12, 3,
     "Pendant bottom 30-36 in above an island countertop; 26-30 in centre to centre; 12 in from the island end; 3 in higher per foot of ceiling above 8 ft",
     "https://pdf.lowes.com/productdocuments/496d5d17-5cfc-46c2-a22e-5e2688b80113/66286712.pdf"),
    ("L02", "Dining table pendant or chandelier", "pendant", "tabletop", 30, 30, 30, 60, 60, "", "", 3,
     "Pendant bottom 30 in above a dining tabletop",
     "https://pdf.lowes.com/productdocuments/496d5d17-5cfc-46c2-a22e-5e2688b80113/66286712.pdf"),
    ("L03", "Wall sconce, general room", "sconce", "floor", 0, "", "", 60, 66, "", "", "",
     "Centre of a wall sconce at 60-66 in above the finished floor in most rooms",
     "https://awayfromobject.com/blogs/journal/how-to-size-and-place-wall-sconces"),
    ("L04", "Bedside sconce", "sconce", "floor", 0, "", "", 48, 60, "", "", "",
     "Bedside sconce 48-60 in above the floor, or 30-36 in above the mattress top",
     "https://www.thisoldhouse.com/lighting/how-to-install-wall-sconces"),
    ("L05", "Bathroom sconces flanking a mirror", "sconce", "floor", 0, "", "", 64, 70, "28-36", "", "",
     "Sconces either side of a mirror at 64-70 in above the floor, 28-36 in apart",
     "https://www.foundrylighting.com/blogs/buying-guides/how-high-to-hang-wall-sconces-every-room"),
    ("L06", "Single fixture above a mirror", "sconce", "floor", 0, "", "", 75, 80, "", "", "",
     "A fixture centred above a bathroom mirror goes at 75-80 in above the floor",
     "https://www.foundrylighting.com/blogs/buying-guides/how-high-to-hang-wall-sconces-every-room"),
    ("L07", "Entryway sconce beside a door", "sconce", "floor", 0, "", "", 66, 72, "", "6-12", "",
     "Entryway sconce at 66-72 in above the floor, 6-12 in out from the door casing",
     "https://www.thisoldhouse.com/lighting/how-to-install-wall-sconces"),
    ("L08", "Hallway sconce run", "sconce", "floor", 0, "", "", 60, 66, "72-96", "", "",
     "Hallway sconces at 60-66 in above the floor, repeated every 6-8 ft",
     "https://www.portfoliolighting.net/portfolio-sconces-lighting.html"),
    ("L09", "Recessed general lighting", "downlight", "floor", 0, "", "", "", "", "height/2", "18-24", "",
     "Space recessed downlights half the ceiling height apart: 48 in at 8 ft, 54 in at 9 ft, 60 in at 10 ft",
     "https://www.philips-hue.com/en-us/explore-hue/faq/lamps/how-far-should-recessed-lights-be-from-the-wall"),
    ("L10", "Recessed wall wash", "downlight", "floor", 0, "", "", "", "", "36-48", "18-24", "",
     "Wall-washing downlights sit 18-24 in out from the wall, 36-48 in apart along it",
     "https://www.philips-hue.com/en-us/explore-hue/faq/lamps/how-far-should-recessed-lights-be-from-the-wall"),
    ("L11", "Recessed over a counter or cabinet run", "downlight", "floor", 0, "", "", "", "", "36-48", "12-18", "",
     "Task downlights over cabinetry sit 12-18 in out from the cabinet face",
     "https://www.philips-hue.com/en-us/explore-hue/faq/lamps/how-far-should-recessed-lights-be-from-the-wall"),
    ("L12", "Adjustable downlight aimed at wall art", "downlight", "floor", 0, "", "", "", "", "", "0.5774 x drop", "",
     "Set the downlight back 0.5774 times the drop from ceiling to art centre so it strikes the art at 30 degrees (4.5 ft drop gives 2.6 ft)",
     "https://www.ehow.com/info_12122704_far-wall-install-can-lights-light-picture.html"),
]

HEAD = ("id,context,fixture,reference_surface,surface_height_in,bottom_above_surface_min_in,bottom_above_surface_max_in,"
        "bottom_above_floor_min_in,bottom_above_floor_max_in,spacing_center_in,offset_in,ceiling_step_in_per_ft,"
        "source_type,source_ref,source_url,last_verified")

import csv
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\lighting-placement.csv"
with io.open(p, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEAD.split(","))
    for r in ROWS:
        w.writerow(list(r[:12]) + ["published_guidance", r[12], r[13], "2026-12-20"])
print("csv rows:", len(ROWS), "->", p)

# ---- 站内数据页 ----
def td(v):
    return "<td>%s</td>" % ("" if v in ("", 0) else v)


body = ["<p><strong>Short answer.</strong> A pendant hangs 30 to 36 in above the island or dining surface; "
        "a wall sconce centres at 60 to 66 in above the floor; recessed downlights sit half the ceiling "
        "height apart. The table below gives the number for each fixture and each surface, with the "
        "publisher it comes from.</p>",
        "<p>These are installation figures published by lighting brands and home-improvement guides, "
        "reproduced with the source beside each row so you can check them yourself. They are not ReeWii "
        "measurements and are not part of the ReeWii Open Data DOI deposit.</p>",
        '<div style="overflow-x:auto"><table><thead><tr><th>#</th><th>Context</th><th>Fixture</th>'
        "<th>Measured above</th><th>Bottom above surface (in)</th><th>Bottom above floor (in)</th>"
        "<th>Centre spacing (in)</th><th>Offset (in)</th><th>Source</th></tr></thead><tbody>"]

for r in ROWS:
    (rid, ctx, fx, surf, sh, bmin, bmax, fmin, fmax, sp, off, step, sref, surl) = r
    rng = "%s-%s" % (bmin, bmax) if bmin != bmax else str(bmin or "")
    frng = "%s-%s" % (fmin, fmax) if (fmin != fmax and fmin != "") else str(fmin or "")
    if surf == "floor":
        surf_txt = "floor"
    else:
        surf_txt = "%s (%s in high)" % (surf, sh)
    body.append("<tr>%s%s%s%s%s%s%s%s<td><a href=\"%s\" rel=\"nofollow noopener\" target=\"_blank\">%s</a></td></tr>"
                % (td(rid), td(ctx), td(fx), td(surf_txt), td(rng), td(frng), td(sp), td(off), surl, "source"))
body.append("</tbody></table></div>")

body.append("<h2>How to use the numbers</h2><ul>"
            "<li>Measure pendant drop from the counter or table top, never from the floor.</li>"
            "<li>Add about 3 in of drop for every foot of ceiling above 8 ft, so a 10 ft ceiling puts an "
            "island pendant at 36 to 42 in above the counter.</li>"
            "<li>Sconce heights are to the centre of the fixture, not to the top or bottom.</li>"
            "<li>Recessed spacing of half the ceiling height is a maximum, not a target; wall-wash rows "
            "sit closer to the wall and closer together.</li></ul>")

body.append("<h2>Sources</h2><ul>"
            "<li>Lowe's, <em>Measuring for Pendant Lighting</em> - pendant 30-36 in above an island, 30 in "
            "above a dining table, 26-30 in spacing, 12 in from the island end.</li>"
            "<li>Quoizel, <em>A Guide to Pendant Light Hanging Heights</em> - 30-36 in above the counter, "
            "66-72 in above the floor on a 36 in counter.</li>"
            "<li>Away From Object, <em>How to Size and Place Wall Sconces</em> - sconce centre 60-66 in.</li>"
            "<li>Foundry Lighting, <em>How High to Hang Wall Sconces</em> - 64-70 in flanking a mirror, "
            "75-80 in above one.</li>"
            "<li>This Old House, <em>How to Install Wall Sconces</em> - bedside 48-60 in, entryway 66-72 in, "
            "6-12 in from a door casing.</li>"
            "<li>Portfolio Lighting - hallway sconces 6-8 ft apart.</li>"
            "<li>Philips Hue, <em>How far should recessed lights be from the wall</em> - half ceiling height "
            "spacing, 18-24 in wall wash, 12-18 in from cabinet face.</li>"
            "<li>eHow, <em>How far from a wall to install can lights to light a picture</em> - 30 degree "
            "aim, setback 0.5774 times the drop.</li></ul>")

body.append("<p>Last verified 2026-12-20. If a manufacturer changes its recommendation, the table changes "
            "with it; the source column is the record of where each number came from.</p>")
HTML = "\n".join(body)

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]


exist = gql('{ pages(first: 1, query: "handle:lighting-placement") { nodes { id handle title } } }')["pages"]["nodes"]
title = "Lighting Placement Heights: Pendants, Sconces and Recessed"
seo_t = "Lighting Placement Heights (in) - Pendants, Sconces, Recessed"
seo_d = ("Pendant 30-36 in above a counter, sconce centre 60-66 in above the floor, recessed spacing half the "
         "ceiling height. A 12-row table with the published source beside every number.")
if exist:
    pid = exist[0]["id"]
    r = gql("""mutation($p: PageUpdateInput!) { pageUpdate(page: $p) { page { id handle } userErrors { field message } } }""",
            {"p": {"id": pid, "body": HTML, "title": title}})
    print("pageUpdate:", r["pageUpdate"]["userErrors"], r["pageUpdate"]["page"]["handle"])
else:
    r = gql("""mutation($p: PageCreateInput!) { pageCreate(page: $p) { page { id handle } userErrors { field message } } }""",
            {"p": {"handle": "lighting-placement", "title": title, "body": HTML, "isPublished": True}})
    print("pageCreate:", r["pageCreate"]["userErrors"], r["pageCreate"]["page"]["handle"])
    pid = r["pageCreate"]["page"]["id"]

# SEO 标题/描述走 global metafields（本版 PageCreateInput 不接受 seo 字段）
seo_mf = [
    {"ownerId": pid, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": seo_t},
    {"ownerId": pid, "namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": seo_d},
]
r2 = gql("""mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""",
         {"m": seo_mf})
print("seo metafields:", r2["metafieldsSet"]["userErrors"], len(r2["metafieldsSet"]["metafields"]))
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\lighting-placement-page.html",
        "w", encoding="utf-8").write(HTML)
print("html chars:", len(HTML))
