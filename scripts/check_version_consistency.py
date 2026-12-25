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

        report.append({"page": h, "ok": not iss, "issues": iss})
        if iss:
            failed += 1

    out = {"truth": {"version": ver, "source": vsrc, "tables": nt, "rows": nr},
           "checked": len(PAGES), "failed": failed, "pages": report}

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
    total_failed = failed + off_failed
    return 0 if not total_failed else 1


if __name__ == "__main__":
    sys.exit(main())
