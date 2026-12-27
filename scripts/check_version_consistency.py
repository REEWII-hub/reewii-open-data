# -*- coding: utf-8 -*-
"""版本口径一致性巡检（每日可跑）。

真值：Zenodo concept DOI 最新版本（`/api/records/<concept>` → 回落 `/api/records/<concept>/versions/latest`），
再回落本地 `dist/zenodo-version.txt`；表数/行数真值取自 `dist/huggingface/data/*.csv` 实际计数。

注意：`/records/<id>/export/json` 返回的不是标准 JSON（JSONDecodeError，line 4 col 1），
历史版本用它做真值会 100% 静默回落本地文件，等于没校验——不要再用。

只查**会误导 AI 的捆绑级断言**，不查每张表自己的 v1.0.0 标签与单表行数（那是正确的）：
1. 双轨表述复现：`Catalogue vX · data vY`
2. 捆绑版本声明：`data vX` / `release vX` / `bundle release vX` / `catalog(ue) release vX`
   / `Version DOI for vX` / `the catalog vX` —— 必须等于最新版；历史语境（superseded / withdrawn /
   previous deposit / first published / documentation only / do not cite）放行
3. 捆绑计数：`N datasets, M rows` / `N tables, M rows` / `N datasets and M rows` —— 必须等于真值；
   历史语境放行
4. Harvard Dataverse DOI：`10.7910` 必须出现在含 withdrawn 的句子附近
5. 页面必须至少出现一次当前版本号（漏更新会被抓）
6. 结构化数据与真值同步：`/pages/open-data` 的 DataCatalog 条目数必须等于表数，
   且带 datePublished；25 个数据表页必须各有一个 Dataset 节点，含 name/description/
   license/datePublished/version/distribution —— 页面正文写 25 但 JSON-LD 只有 24
   是 2026-12-25 实际发生过的一次漏（lighting-placement 无 metafield）
7. 主题里写死的表层计数：`All N sizing tables`（页脚）与 `All N datasets, with CSV and JSON`
   （分类区 `snippets/rw-sizing-links.liquid`）里的 N 必须等于真值表数 —— 2026-12-25
   这两处一个停在 24、一个停在 7，正文全对但页脚/分类区在骗 AI
8. PDP 描述区图片不得被裁：抽样商品页里 `.pdpd-media` 不得再有 `aspect-ratio:16/10`，
   `.pdpd-media img` 必须是 `object-fit: contain` + `height:auto` —— 2026-12-25 因为
   cover + 16:10 把 1:1 商品图和尺寸图上下各裁 17–19%
9. PDP 场景卡片必须可点：`pdp-scn__card` 必须是 `<a href="/collections/...">`，
   且网格不能再回退到 `minmax(230px, 262px)`（会把卡片挤在左边留一大块空白）

用法: python scripts/check_version_consistency.py [--json PATH] [--no-offsite]
退出码：0 干净 / 1 有问题 / 2 真值取不到
"""
import argparse
import json
import os
import re
import sys
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy", "ALL_PROXY", "all_proxy"):
    os.environ.pop(k, None)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
CONCEPT = "25243603"
PAGES = [
    "open-data", "cite-reewii-open-data", "open-data-changelog",
    "bar-stool-height", "bathroom-vanity-clearance", "bedroom-circulation", "bookshelf-depth-sizes",
    "closet-aisle", "closet-depth-sizes", "coffee-table-sizes", "crib-clearance", "curtain-rod-length",
    "desk-chair-clearance", "dining-chair-pullout", "dining-table-sizes", "doorway-stair-clearance",
    "dresser-clearance", "furniture-clearance-dimensions", "kitchen-island-aisle-width",
    "laundry-clearance", "lighting-placement", "mattress-sizes", "nightstand-height", "rug-sizes",
    "sideboard-depth", "sofa-sizes", "tv-size-viewing-distance", "wall-art-hanging-height",
]
HISTORY = ("superseded", "withdrawn", "previous deposit", "first published", "first shipped",
           "documentation only", "do not cite", "not citable", "earlier", "was v", "onward",
           "held ", "understate")

# 主题里写死的表层计数文案（页脚、分类区数据集链接），N 必须等于真值表数
COUNT_LABEL = re.compile(r"All\s+(\d+)\s+(sizing\s+tables|datasets|data\s+tables|tables)", re.I)
# PDP 描述区图片必须完整（contain + 自然高度），不能被固定比例裁切
PDP_BLOCK = re.compile(r"\.pdpd-media\s*\{([^}]*)\}", re.S)
PDP_IMG = re.compile(r"\.pdpd-media\s+img\s*\{([^}]*)\}", re.S)

# 内容页抽样：风格页 / 场景页 / 实景案例，必须带可见 FAQ + 一致的 FAQPage
CONTENT_FAQ_PAGES = [
    "style-japandi",
    "style-scandinavian",
    "look-br-the-slow-morning",
    "look-ho-small-space-studio",
    "look-od-golden-hour-lounge",
    "room-tour-mayas-sunlit-oakland-living-room",
    "shop-by-style",
    "inspiration-living-room",
    "customer-room-tours",
]

# 站外副本：AI 引擎读到的往往不是主站，而是这些副本。
# 第三项 = 是否需要走代理，第四项 = 已知阻塞原因（写在报告里给人看）
OFFSITE = [
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/?vc=1", False, ""),
    ("netlify", "https://reewii-open-data-explorer.netlify.app/?vc=1", False, ""),
    ("vercel", "https://reewii-open-data-explorer.vercel.app/?vc=1", True, ""),
    ("cfpages", "https://reewii-open-data.pages.dev/?vc=1", False, ""),
    ("neocities", "https://reewii-open-data.neocities.org/?vc=1", False, ""),
    ("render", "https://reewii-open-data.onrender.com/?vc=1", False,
     "无 deploy hook / API token，需 Render 后台手动 Deploy"),
    ("pypi", "https://pypi.org/pypi/reewii-open-data/json", True,
     "项目页 HTML 需 JS 渲染，改读 JSON API"),
    ("figshare", "https://api.figshare.com/v2/articles/35336998", True,
     "16 表早期快照；只需把指向最新版的语句改到当前口径，改元数据需 figshare 登录"),
    ("hf-dataset-card", "https://huggingface.co/datasets/reewii/reewii-open-data/raw/main/README.md", True, ""),
    ("hf-space", "https://huggingface.co/spaces/reewii/reewii-open-data-explorer/raw/main/index.html", True, ""),
    ("kaggle", "https://www.kaggle.com/datasets/reewiishop/reewii-open-data", False,
     "数据集属 REEWIIshop，本机 kaggle 凭据是 reewii 账号（403），需该账号 token"),
    ("readthedocs", "https://reewii-data-reference.readthedocs.io/en/latest/?vc=1", False,
     "webhook 未生效，需登录 RTD 后台点 Build version"),
]
# 副本上出现即算错的具体旧值（命中历史语境词放行）
STALE = [
    (r"\b275\s+rows\b", "旧行数 275 rows"),
    (r"\b24\s+(?:CSV\s+)?tables\b", "旧表数 24 tables"),
    (r"\b24\s+datasets\b", "旧表数 24 datasets"),
    (r"\b422\s+columns\b", "旧列数 422 columns"),
    (r"v2\.2\.0\b", "旧版本 v2.2.0"),
    (r"zenodo\.25290889", "旧版本 DOI 25290889"),
    (r'collectionName="[^"]*dataverse[^"]*"', "Dataverse 集合引用"),
]

BUNDLE_VER = re.compile(
    r"(?:bundle\s+release|release|catalogue\s+release|catalog\s+release|catalog|data)\s+"
    r"v?(\d+\.\d+\.\d+)|Version DOI for v(\d+\.\d+\.\d+)", re.I)
COUNT = re.compile(r"(\d+)\s+(?:furniture dimension and clearance\s+)?(?:datasets|tables)\s*,?\s*"
                   r"(?:and\s+)?(\d+)\s+rows", re.I)


def _get_json(op, url):
    raw = op.open(urllib.request.Request(
        url, headers={**UA, "Accept": "application/json"}), timeout=45).read()
    return json.loads(raw.decode())


def truth_version():
    """Zenodo 最新版本号。concept 记录本身就指向最新版。"""
    op = urllib.request.build_opener(urllib.request.ProxyHandler(
        {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
    for url in ("https://zenodo.org/api/records/%s" % CONCEPT,
                "https://zenodo.org/api/records/%s/versions/latest" % CONCEPT):
        try:
            j = _get_json(op, url)
            ver = (j.get("metadata") or {}).get("version")
            if ver:
                # 顺手刷新本地兜底文件，避免本地值与线上漂移
                try:
                    p = os.path.join(ROOT, "dist", "zenodo-version.txt")
                    open(p, "w", encoding="utf-8").write(ver.strip() + "\n")
                except Exception:
                    pass
                return ver.strip(), "zenodo"
        except Exception:
            continue
    p = os.path.join(ROOT, "dist", "zenodo-version.txt")
    if os.path.exists(p):
        return open(p, encoding="utf-8").read().strip(), "local-file"
    return None, "unknown"


def truth_counts():
    d = os.path.join(ROOT, "dist", "huggingface", "data")
    if not os.path.isdir(d):
        return None, None
    files = [f for f in os.listdir(d) if f.endswith(".csv")]
    rows = 0
    for f in files:
        with open(os.path.join(d, f), encoding="utf-8") as fh:
            rows += max(0, sum(1 for _ in fh) - 1)
    return len(files), rows


def text_of(html):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", t)


def is_history(win):
    w = win.lower()
    return any(k in w for k in HISTORY)


DATA_PAGES = [p for p in PAGES if p not in ("open-data", "cite-reewii-open-data", "open-data-changelog")]


def jsonld_objects(html):
    """把所有 application/ld+json 块解析出来，摊平成一维对象列表。"""
    out = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         html, re.S | re.I):
        try:
            obj = json.loads(m.group(1).strip())
        except Exception:
            continue
        out.extend(obj if isinstance(obj, list) else [obj])
    return out


def schema_issues(html, handle, nt):
    """结构化数据是否与真值一致：目录条目数、每页有没有 Dataset。

    这类漏不会在页面文字上暴露：正文写 25 表、DataCatalog 却只有 24 条，
    或者最新那张表根本没有 Dataset 节点（AI 读侧等于不存在）。
    """
    iss = []
    nodes = [n for n in jsonld_objects(html) if isinstance(n, dict)]
    catalogs = [n for n in nodes if "DataCatalog" in str(n.get("@type"))]
    datasets = [n for n in nodes if "Dataset" in str(n.get("@type"))]
    if handle == "open-data":
        if not catalogs:
            iss.append("no DataCatalog JSON-LD")
        else:
            cat = catalogs[0]
            n = len(cat.get("dataset") or [])
            if n != nt:
                iss.append("DataCatalog lists %d datasets != %d tables" % (n, nt))
            if not cat.get("datePublished"):
                iss.append("DataCatalog missing datePublished")
    elif handle in DATA_PAGES:
        if not datasets:
            iss.append("no Dataset JSON-LD on dataset page")
        else:
            miss = [k for k in ("name", "description", "license", "datePublished",
                                "version", "distribution") if k not in datasets[0]]
            if miss:
                iss.append("Dataset JSON-LD missing " + ",".join(miss))
    return iss


def count_label_issues(html, nt):
    """主题里写死的表层计数（页脚 All N sizing tables、分类区 All N datasets）必须等于真值。"""
    iss = []
    for m in COUNT_LABEL.finditer(text_of(html)):
        n = int(m.group(1))
        if n != nt:
            iss.append("stale count label '%s' != %d tables" % (" ".join(m.group(0).split()), nt))
    return iss


def pdp_issues(op, handles):
    """抽样商品页：描述区图片必须是 contain + 自然高度，不能被固定比例裁切。"""
    rows = []
    for h in handles:
        url = "https://reewii.com/products/%s?vc=1" % h
        try:
            html = op.open(urllib.request.Request(url, headers=UA), timeout=90).read().decode("utf-8", "ignore")
        except Exception as e:
            rows.append({"product": h, "ok": False, "issues": ["fetch: " + str(e)[:70]]})
            continue
        iss = []
        blk = PDP_BLOCK.search(html)
        img = PDP_IMG.search(html)
        if not blk or not img:
            iss.append("pdp-description CSS not found in page")
        else:
            b, i = blk.group(1), img.group(1)
            if re.search(r"aspect-ratio", b):
                iss.append(".pdpd-media still locked to aspect-ratio (crops image)")
            if "cover" in i:
                iss.append(".pdpd-media img still object-fit: cover (crops image)")
            if "contain" not in i:
                iss.append(".pdpd-media img missing object-fit: contain")
            if "height: auto" not in i.replace("height:auto", "height: auto"):
                iss.append(".pdpd-media img missing height:auto")

        # 场景卡片必须可点（2026-12-25：原来是非链接 <article>，鼠标点了没反应）
        if 'pdp-scn__card' in html:
            if re.search(r'<article class="pdp-scn__card"', html):
                iss.append("scenario cards still non-clickable <article>")
            if not re.search(r'<a class="pdp-scn__card" href="/collections/', html):
                iss.append("scenario cards missing collection link")
            if "minmax(230px, 262px)" in html:
                iss.append("scenario grid still capped at 262px (leaves empty gap)")

        rows.append({"product": h, "ok": not iss, "issues": iss})
    return rows


def geo_entry_issues(op):
    """GEO 入口断言：AI 爬虫不被整站禁、首页 FAQ 可被摘录、llms.txt 带交易事实、sitemap 可达。"""
    iss = []

    # 1) robots.txt：不允许出现「某个 UA 被 Disallow: /」的整站封锁
    try:
        robots = op.open(urllib.request.Request(
            "https://reewii.com/robots.txt?vc=1", headers=UA), timeout=60).read().decode("utf-8", "ignore")
        blocked = re.findall(r"User-agent:\s*([^\n#]+)\nDisallow:\s*/\s*\n", robots)
        if blocked:
            iss.append("robots.txt blocks whole site for: %s" % ", ".join(b.strip() for b in blocked))
        for bot in ("GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Bytespider", "meta-externalagent"):
            seg = re.search(r"User-agent:\s*%s\s*\n((?:[ \t]*(?:Allow|Disallow):[^\n]*\n)+)" % bot, robots)
            if not seg or not re.search(r"Allow:\s*/\s*\n", seg.group(1)):
                iss.append("robots.txt missing Allow: / for %s" % bot)
    except Exception as e:
        iss.append("robots.txt fetch failed: " + str(e)[:60])

    # 2) 首页：正好一个 FAQPage，且问题数 >= 5（AI 引用品牌问题的主入口）
    try:
        home = ""
        for attempt in range(3):
            try:
                home = op.open(urllib.request.Request(
                    "https://reewii.com/?vc=%d" % attempt, headers=UA), timeout=150).read().decode("utf-8", "ignore")
                break
            except Exception:
                if attempt == 2:
                    raise
        faqs = []
        for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', home, re.S):
            if '"FAQPage"' in m.group(1):
                try:
                    faqs.append(json.loads(m.group(1).strip()))
                except Exception:
                    iss.append("home FAQPage JSON unparsable")
        if not faqs:
            iss.append("home page has no FAQPage")
        else:
            nq = len((faqs[0].get("mainEntity") or []))
            if nq < 5:
                iss.append("home FAQPage has only %d questions" % nq)
            if "Where does ReeWii ship from" not in home:
                iss.append("home FAQ questions not visible in HTML (schema/visible mismatch)")
    except Exception as e:
        iss.append("home fetch failed: " + str(e)[:60])

    # 3) llms.txt / agents.md：交易事实必须写清楚，AI 才能直接引用    try:
        llms = op.open(urllib.request.Request(
            "https://reewii.com/llms.txt?vc=1", headers=UA), timeout=90).read().decode("utf-8", "ignore")
        if "## Shipping, returns and service facts" not in llms:
            iss.append("llms.txt missing shipping/returns facts section")
        for needle, label in (("no minimum order value", "free-shipping fact"),
                              ("30 days from delivery", "30-day return window"),
                              ("warranty", "warranty fact"),
                              ("El Monte, California", "ship-from location")):
            if needle.lower() not in llms.lower():
                iss.append("llms.txt missing %s" % label)
    except Exception as e:
        iss.append("llms.txt fetch failed: " + str(e)[:60])

    # 4) 内容页（风格 / 场景 / 实景案例）必须带可见 FAQ + 一致的 FAQPage
    for h in CONTENT_FAQ_PAGES:
        try:
            html = op.open(urllib.request.Request(
                "https://reewii.com/pages/%s?vc=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
        except Exception as e:
            iss.append("%s fetch failed: %s" % (h, str(e)[:50]))
            continue
        vis = re.findall(r'class="rw-faq__q">([^<]+)<', html)
        q = None
        for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
            if '"FAQPage"' in m.group(1):
                try:
                    q = json.loads(m.group(1).strip())
                except Exception:
                    q = None
        names = [x.get("name") for x in (q or {}).get("mainEntity", [])]
        if len(vis) < 3:
            iss.append("%s: content-page FAQ missing or too short (%d visible)" % (h, len(vis)))
        elif names != vis:
            iss.append("%s: FAQPage schema does not match visible Q&A (%d vs %d)" % (h, len(names), len(vis)))

    # 5) 页面级结构化数据：原本缺 WebPage 族 / 面包屑的功能页必须补齐（抽样）
    for h, need_bc in (("contact", True), ("seasonal", True), ("log-in-to-view-price", True),
                       ("refund-policy", False), ("open-data-changelog", False),
                       ("about", False), ("bulk-order", False)):
        try:
            html = op.open(urllib.request.Request(
                "https://reewii.com/pages/%s?vc=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
        except Exception as e:
            iss.append("%s fetch failed: %s" % (h, str(e)[:50]))
            continue
        types = set()
        for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
            try:
                stack = [json.loads(m.group(1).strip())]
            except Exception:
                continue
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    t = x.get("@type")
                    if isinstance(t, list):
                        types.update(t)
                    elif t:
                        types.add(t)
                    stack += [v for v in x.values() if isinstance(v, (dict, list))]
                elif isinstance(x, list):
                    stack += x
        if not types & {"WebPage", "AboutPage", "ContactPage", "FAQPage", "TechArticle"}:
            iss.append("%s: no WebPage-family schema" % h)
        if need_bc and "BreadcrumbList" not in types:
            iss.append("%s: no BreadcrumbList" % h)

    # 6) sitemap 必须可读，且带产品/集合/页面分片
    sm_ok = False
    for attempt in range(2):
        try:
            sm = op.open(urllib.request.Request(
                "https://reewii.com/sitemap.xml?vc=%d" % attempt, headers=UA), timeout=45).read().decode("utf-8", "ignore")
            locs = re.findall(r"<loc>([^<]+)</loc>", sm)
            if locs:
                sm_ok = True
                for kind in ("products", "collections", "pages"):
                    if not any("/sitemap_%s_" % kind in l for l in locs):
                        iss.append("sitemap.xml missing %s shards" % kind)
                break
        except Exception as e:
            if attempt == 1:
                iss.append("sitemap.xml unreadable: " + str(e)[:60])
    if not sm_ok and not any("sitemap.xml" in i for i in iss):
        iss.append("sitemap.xml unreadable")

    return iss


def _fetch(url, use_proxy):
    handler = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"} if use_proxy else {}
    op = urllib.request.build_opener(urllib.request.ProxyHandler(handler))
    return op.open(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "ignore")


def check_offsite(ver, nt, nr):
    """站外副本断言：旧值清零、当前版本或当前计数出现过。"""
    rows = []
    for name, url, proxied, hint in OFFSITE:
        try:
            raw = _fetch(url, proxied)
        except Exception as e:
            rows.append({"site": name, "url": url, "ok": False, "hint": hint,
                         "issues": ["fetch: " + str(e)[:80]]})
            continue
        is_md = not raw.lstrip().startswith("<")
        t = raw if is_md else text_of(raw)
        iss = []

        # 1) 双轨版本表述
        if re.search(r"Catalogue\s+v?\d+\.\d+\.\d+\s*[·|-]\s*data", t, re.I):
            iss.append("dual-version phrasing is back")

        # 2) 具体旧值（历史语境放行）
        for pat, label in STALE:
            for m in re.finditer(pat, t, re.I):
                win = t[max(0, m.start() - 140):m.end() + 90]
                if is_history(win):
                    continue
                iss.append("%s | %s" % (label, re.sub(r"\s+", " ", win).strip()[:110]))
                break

        # 3) 捆绑版本 / 捆绑计数
        for m in BUNDLE_VER.finditer(t):
            v = m.group(1) or m.group(2)
            if v == ver:
                continue
            win = t[max(0, m.start() - 100):m.end() + 60]
            if is_history(win):
                continue
            iss.append("bundle version v%s != latest v%s | %s" % (v, ver, re.sub(r"\s+", " ", win).strip()[:110]))
        for m in COUNT.finditer(t):
            a, b = int(m.group(1)), int(m.group(2))
            if (a, b) == (nt, nr):
                continue
            win = t[max(0, m.start() - 90):m.end() + 60]
            if is_history(win):
                continue
            iss.append("bundle count %d/%d != %d/%d | %s" % (a, b, nt, nr, m.group(0)))

        # 4) Dataverse DOI 必须带 withdrawn
        for m in re.finditer(r"10\.7910", t):
            win = t[max(0, m.start() - 170):m.start() + 170].lower()
            if "withdrawn" not in win:
                iss.append("Dataverse DOI without withdrawn label")

        # 5) 必须出现当前版本号或当前计数（副本口径要能被引擎读到真值）
        cur = ("v" + ver) in t or ("version: " + ver) in t or ('"version": "' + ver) in t
        cur = cur or re.search(r"\b%d\s+(?:CSV\s+)?(?:tables|datasets)\b" % nt, t) is not None
        cur = cur or re.search(r"\b%d\s+rows\b" % nr, t) is not None
        if not cur:
            iss.append("no current version v%s and no current counts %d/%d" % (ver, nt, nr))

        rows.append({"site": name, "url": url, "ok": not iss, "hint": hint, "issues": iss[:8]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=os.path.join(ROOT, "dist", "version_consistency.json"))
    ap.add_argument("--no-offsite", action="store_true", help="跳过站外副本巡检")
    args = ap.parse_args()

    ver, vsrc = truth_version()
    nt, nr = truth_counts()
    print("truth: version=%s (%s) | tables=%s rows=%s" % (ver, vsrc, nt, nr))
    if not ver or not nt:
        print("FATAL: 真值缺失")
        return 2

    report, failed = [], 0
    for h in PAGES:
        try:
            html = urllib.request.urlopen(urllib.request.Request(
                "https://reewii.com/pages/%s?vc=1" % h, headers=UA), timeout=90).read().decode("utf-8", "ignore")
        except Exception as e:
            report.append({"page": h, "ok": False, "issues": ["fetch: " + str(e)[:70]]})
            failed += 1
            continue
        t = text_of(html)
        iss = []

        if re.search(r"Catalogue\s+v?\d+\.\d+\.\d+\s*·\s*data", t, re.I):
            iss.append("dual-version phrasing is back")

        for m in BUNDLE_VER.finditer(t):
            v = m.group(1) or m.group(2)
            if v == ver:
                continue
            win = t[max(0, m.start() - 100):m.end() + 60]
            if is_history(win):
                continue
            iss.append("bundle version v%s != latest v%s | %s" % (v, ver, win.strip()[:110]))

        for m in COUNT.finditer(t):
            a, b = int(m.group(1)), int(m.group(2))
            if (a, b) == (nt, nr):
                continue
            win = t[max(0, m.start() - 90):m.end() + 60]
            if is_history(win):
                continue
            iss.append("bundle count %d/%d != %d/%d | %s" % (a, b, nt, nr, m.group(0)))

        for m in re.finditer(r"10\.7910", t):
            win = t[max(0, m.start() - 170):m.start() + 170].lower()
            if "withdrawn" not in win:
                iss.append("Dataverse DOI without withdrawn label")

        if ("v" + ver) not in t:
            iss.append("page never states current version v%s" % ver)

        iss.extend(schema_issues(html, h, nt))
        iss.extend(count_label_issues(html, nt))

        report.append({"page": h, "ok": not iss, "issues": iss})
        if iss:
            failed += 1

    # ---- PDP 描述区图片完整性（抽样商品页） ----
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    pdp_rows = []
    try:
        sm = op.open(urllib.request.Request(
            "https://reewii.com/sitemap_products_1.xml?from=1&to=9999", headers=UA),
            timeout=60).read().decode("utf-8", "ignore")
        hs = list(dict.fromkeys(re.findall(r"https://reewii\.com/products/([a-z0-9\-]+)", sm)))
    except Exception:
        hs = []
    if len(hs) < 2:
        hs = ["s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"]
    sample = hs[:2] + hs[len(hs) // 2:len(hs) // 2 + 1]
    pdp_rows = pdp_issues(op, list(dict.fromkeys(sample)))
    pdp_failed = sum(1 for r in pdp_rows if not r["ok"])

    geo_iss = geo_entry_issues(op)

    out = {"truth": {"version": ver, "source": vsrc, "tables": nt, "rows": nr},
           "checked": len(PAGES), "failed": failed, "pages": report,
           "pdp_images": {"checked": len(pdp_rows), "failed": pdp_failed, "products": pdp_rows},
           "geo_entry": {"ok": not geo_iss, "issues": geo_iss}}

    off_rows, off_failed = [], 0
    if not args.no_offsite:
        off_rows = check_offsite(ver, nt, nr)
        off_failed = sum(1 for r in off_rows if not r["ok"])
    out["offsite"] = {"checked": len(off_rows), "failed": off_failed, "sites": off_rows}

    os.makedirs(os.path.dirname(args.json), exist_ok=True)
    json.dump(out, open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    for r in report:
        print("%-34s %s" % (r["page"], "PASS" if r["ok"] else "FAIL"))
        for i in r["issues"]:
            print("    -", i)
    print("\n%d checked, %d failed" % (len(PAGES), failed))

    if pdp_rows:
        print("\n--- PDP description images (sample) ---")
        for r in pdp_rows:
            print("%-56s %s" % (r["product"][:56], "PASS" if r["ok"] else "FAIL"))
            for i in r["issues"]:
                print("    -", i)
        print("\n%d pdp checked, %d failed" % (len(pdp_rows), pdp_failed))

    if off_rows:
        print("\n--- offsite copies ---")
        for r in off_rows:
            print("%-16s %s" % (r["site"], "PASS" if r["ok"] else "FAIL"))
            for i in r["issues"]:
                print("    -", i)
            if not r["ok"] and r["hint"]:
                print("    > 修复前提:", r["hint"])
        print("\n%d offsite checked, %d failed" % (len(off_rows), off_failed))

    print("\nreport -> %s" % args.json)
    print("\n--- GEO entry ---")
    print("PASS" if not geo_iss else "FAIL")
    for i in geo_iss:
        print("    -", i)
    total_failed = failed + off_failed + pdp_failed + (1 if geo_iss else 0)
    return 0 if not total_failed else 1


if __name__ == "__main__":
    sys.exit(main())
