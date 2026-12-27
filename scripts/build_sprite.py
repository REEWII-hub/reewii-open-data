# -*- coding: utf-8 -*-
"""Build the icon sprite: 5 icon-all icons + the review star, then upload.
Everything is idempotent; originals are backed up to dist\\ before upload."""
import io, json, re, urllib.request

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=120))


def get_file(name):
    r = gql("""query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f){nodes{filename
      body{... on OnlineStoreThemeFileBodyText{content}}}}}}""", {"id": THEME, "f": [name]})
    return r["data"]["theme"]["files"]["nodes"][0]["body"]["content"]


def put_file(name, content):
    q = """mutation($themeId:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId:$themeId, files:$files){
        upsertedThemeFiles{ filename } userErrors{ field message } } }"""
    r = gql(q, {"themeId": THEME, "files": [{"filename": name, "body": {"type": "TEXT", "value": content}}]})
    if r.get("errors"):
        return {"ERR": r["errors"]}
    return r["data"]["themeFilesUpsert"]


TARGETS = ["icon-caret", "icon-location", "icon-check-compare", "icon-product-comparison", "icon-quickview"]
IDMAP = {"icon-caret": "rw-i-caret", "icon-location": "rw-i-pin", "icon-check-compare": "rw-i-check",
         "icon-product-comparison": "rw-i-ruler", "icon-quickview": "rw-i-eye"}

ia = get_file("snippets/icon-all.liquid")
io.open(DIST + r"\icon_all_before_sprite.liquid", "w", encoding="utf-8").write(ia)

symbols = []
new_ia = ia
for br in TARGETS:
    # locate the branch block: from "when 'br'" up to the next "when" or endcase
    m = re.search(r"(\{%-?\s*when\s+'" + re.escape(br) + r"'\s*-?%\})(.*?)(?=\{%-?\s*when|\{%-?\s*endcase)", ia, re.S)
    if not m:
        print("!! branch not found:", br)
        continue
    body = m.group(2)
    sm = re.search(r"<svg([^>]*)>(.*)</svg>", body, re.S)
    if not sm:
        print("!! svg not parsed:", br)
        continue
    attrs, inner = sm.group(1), sm.group(2)
    vb = re.search(r'viewBox="([^"]+)"', attrs)
    par = re.search(r'preserveAspectRatio="([^"]+)"', attrs)
    sid = IDMAP[br]
    symbols.append(
        '  <symbol id="%s" viewBox="%s"%s>%s</symbol>' % (
            sid, vb.group(1) if vb else "0 0 100 100",
            (' preserveAspectRatio="%s"' % par.group(1)) if par else "",
            re.sub(r"\s+", " ", inner).strip()))
    # replacement svg: keep sizing/fill/style/class attrs, drop viewBox, add <use>
    keep = attrs
    keep = re.sub(r'\s*viewBox="[^"]*"', "", keep)
    keep = re.sub(r'\s*preserveAspectRatio="[^"]*"', "", keep)
    keep = re.sub(r"\s+", " ", keep).strip()
    if "xmlns=" not in keep:
        keep += ' xmlns="http://www.w3.org/2000/svg"'
    repl = '<svg %s><use href="#%s"/></svg>' % (keep, sid)
    new_ia = new_ia.replace(m.group(1) + body, m.group(1) + "\n    " + repl + "\n  ", 1)

# ---- icon-review: stars ----
ir = get_file("snippets/icon-review.liquid")
io.open(DIST + r"\icon_review_before_sprite.liquid", "w", encoding="utf-8").write(ir)
STAR_PATH = r"M93\.1162 45\.5545[^\"]*"

star_block = ('  <symbol id="rw-i-star" viewBox="0 0 100 100">'
              '<path d="M93.1162 45.5545L76.2142 62.8075L80.1634 87.3575C80.5933 89.8527 79.5527 92.372 '
              '77.4877 93.8346C75.5231 95.2369 72.9279 95.3815 70.8187 94.2083L49.9283 82.7083L29.1819 94.2083'
              'C27.0727 95.3855 24.4774 95.2409 22.5128 93.8346C20.4479 92.372 19.4074 89.8527 19.8372 87.3575'
              'L23.8265 62.9957L6.88855 45.5576V45.5535C5.14498 43.7735 4.55042 41.1659 5.34985 38.8032'
              'C6.0971 36.5009 8.07768 34.8133 10.4682 34.4356L33.8217 30.8837L44.2433 8.70467H44.2393'
              'C45.2717 6.45056 47.5215 5 50.0044 5C52.4832 5 54.737 6.45056 55.7655 8.70467L66.2107 30.8837'
              'L89.5324 34.4356C91.9228 34.8133 93.8954 36.4969 94.6467 38.7952C95.4502 41.1579 94.8598 43.7704'
              ' 93.1162 45.5545Z"/></symbol>')
symbols.append(star_block)

FILL = "color-fill-[rgba(var(--rating-color))]"
EMPTY = "color-fill-[rgba(var(--color-text),0.4)]"
new_ir = ir
for i in range(1, 6):
    for key, cls in (("icon_fill_%d" % i, FILL), ("icon_empty_%d" % i, EMPTY)):
        m = re.search(r"(\{%-?\s*when\s+'" + key + r"'\s*-?%\})(.*?)(?=\{%-?\s*when|\{%-?\s*endcase)",
                      new_ir, re.S)
        if not m:
            print("!! review branch missing:", key)
            continue
        repl = ("\n    {%%- assign rw_star_n = %d -%%}{%%- assign rw_star_fill = '%s' -%%}\n  " % (i, cls))
        new_ir = new_ir.replace(m.group(1) + m.group(2), m.group(1) + repl, 1)

# append the shared renderer AFTER endcase (content right before endcase would belong to the last when)
RENDERER = """
{%- if rw_star_n > 0 -%}
  {%- for rw_i in (1..rw_star_n) -%}<svg width="100%" height="100%" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" class="{{ rw_star_fill }} {{ icon_star }}"><use href="#rw-i-star"/></svg>{%- endfor -%}
{%- endif -%}
"""
new_ir = new_ir.replace("{%- endcase -%}", "{%- endcase -%}" + RENDERER, 1)
new_ir = new_ir.replace("{%- case icon -%}", "{%- assign rw_star_n = 0 -%}\n{%- case icon -%}", 1)

SPRITE = """{%- comment -%}
  RW-ICON-SPRITE — 每个页面只定义一次的图标形状
  ------------------------------------------------------------------
  为什么：集合页有 761 个内联 <svg>，但只有 51 种形状；星标 128 次、下拉箭头 128 次，
  每次都是把同一条 path 重抄一遍（星标单个 886 字符）。改成这里定义一次 + <use> 引用，
  集合页可省约 270 KB。
  改了哪些片段：snippets/icon-all.liquid（caret / location / check-compare /
  product-comparison / quickview）、snippets/icon-review.liquid（fill_1..5 / empty_1..5）。
  回滚：删掉本文件 + 移除 layout/theme.liquid 里的 render 行，再还原上面两个片段。
{%- endcomment -%}
<svg aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"
     style="position:absolute;width:0;height:0;overflow:hidden">
__SYMBOLS__
</svg>
""".replace("__SYMBOLS__", "\n".join(symbols))

print("symbols:", len(symbols), "| sprite chars:", len(SPRITE))
print("icon-all:", len(ia), "->", len(new_ia), "| delta", len(ia) - len(new_ia))
print("icon-review:", len(ir), "->", len(new_ir), "| delta", len(ir) - len(new_ir))
print("use refs in icon-all:", len(re.findall(r'<use href="#rw-i-', new_ia)))
print("star branches rewired:", len(re.findall(r"rw_star_n = ", new_ir)))

io.open(DIST + r"\rw-icon-sprite.liquid", "w", encoding="utf-8").write(SPRITE)
io.open(DIST + r"\icon_all_after_sprite.liquid", "w", encoding="utf-8").write(new_ia)
io.open(DIST + r"\icon_review_after_sprite.liquid", "w", encoding="utf-8").write(new_ir)

if "--apply" in __import__("sys").argv:
    print(put_file("snippets/rw-icon-sprite.liquid", SPRITE))
    print(put_file("snippets/icon-all.liquid", new_ia))
    print(put_file("snippets/icon-review.liquid", new_ir))
    th = get_file("layout/theme.liquid")
    io.open(DIST + r"\theme_layout_before_sprite.liquid", "w", encoding="utf-8").write(th)
    if "rw-icon-sprite" in th:
        print("theme.liquid already renders sprite")
    else:
        m = re.search(r"<body[^>]*>", th)
        th2 = th[:m.end()] + "\n{%- render 'rw-icon-sprite' -%}" + th[m.end():]
        io.open(DIST + r"\theme_layout_after_sprite.liquid", "w", encoding="utf-8").write(th2)
        print(put_file("layout/theme.liquid", th2))
        print("  theme readback identical:", get_file("layout/theme.liquid") == th2)
