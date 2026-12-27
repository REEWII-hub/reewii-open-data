# -*- utf-8 -*-
"""Firecrawl GEO 探针：①抓自家关键页看 AI 可读正文②用 search 看买家问题里我们的占位。

用法：python scripts/firecrawl_geo_probe.py [--queries N] [--limit N]
结果落 dist/firecrawl_geo_probe.json
"""
import argparse, io, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firecrawl as fc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

PAGES = [
    "https://reewii.com/pages/llms-txt",
    "https://reewii.com/pages/cite-reewii-open-data",
    "https://reewii.com/pages/sofa-sizes",
    "https://reewii.com/pages/rug-sizes",
]

QUERIES = [
    "sofa size for 12 by 14 living room",
    "what size rug for queen bed",
    "dining table size for 6 people clearance needed",
    "apartment furniture clearance chart",
    "how much clearance behind a sofa",
    "mattress sizes chart US dimensions",
    "open furniture dimension dataset citation",
]

OWN = "reewii.com"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", type=int, default=len(QUERIES))
    ap.add_argument("--limit", type=int, default=5)
    a = ap.parse_args()
    key = fc.load_key()
    out = {"generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "pages": [], "search": []}

    print("== 1) 自家页面 AI 可读正文")
    for u in PAGES:
        r, err = fc.call("/v2/scrape", {"url": u, "formats": ["markdown"], "onlyMainContent": True}, False, key)
        if err:
            print("  FAIL", u, err)
            out["pages"].append({"url": u, "error": err})
            continue
        d = r.get("data") or {}
        md = d.get("markdown") or ""
        title = (d.get("metadata") or {}).get("title")
        flags = {
            "faq_schema_in_md": "FAQPage" in md,
            "has_table": "|" in md,
            "doi": "10.5281/zenodo" in md,
            "price_mention": "$" in md,
        }
        print("  %-52s chars=%-6d title=%s" % (u.replace("https://reewii.com", ""), len(md), (title or "")[:40]))
        out["pages"].append({"url": u, "chars": len(md), "title": title, "flags": flags})

    print("\n== 2) 买家问题里我们的占位")
    for q in QUERIES[:a.queries]:
        r, err = fc.call("/v2/search", {"query": q, "limit": a.limit}, False, key)
        if err:
            print("  FAIL", q, err)
            out["search"].append({"query": q, "error": err})
            time.sleep(2)
            continue
        web = (r.get("data") or {}).get("web") or []
        doms = []
        pos = None
        for i, it in enumerate(web, 1):
            u = it.get("url") or ""
            dom = u.split("//")[-1].split("/")[0]
            doms.append(dom)
            if OWN in dom and pos is None:
                pos = i
        print("  [%s] %s" % ("命中 #%d" % pos if pos else "未命中", q))
        print("       ", ", ".join(doms[:5]) or "(空)")
        out["search"].append({"query": q, "posts": len(web), "own_rank": pos, "domains": doms})
        time.sleep(3)

    p = os.path.join(DIST, "firecrawl_geo_probe.json")
    io.open(p, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2))
    hits = [s for s in out["search"] if s.get("own_rank")]
    print("\n汇总：%d/%d 个问题在 Top%d 里出现 reewii.com -> %s" % (
        len(hits), len([s for s in out["search"] if "error" not in s]), a.limit, p))


if __name__ == "__main__":
    main()
