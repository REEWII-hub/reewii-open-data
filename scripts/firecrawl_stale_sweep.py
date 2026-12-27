# -*- coding: utf-8 -*-
"""用 Firecrawl 扫站外旧口径副本：搜「16 tables / 24 tables / 275 rows / v2.2.0」等旧值，
并把命中的页面抓成 markdown 摘要，输出 dist/firecrawl_stale_sweep.json 便于逐条处置。
用法：python scripts/firecrawl_stale_sweep.py [--apply]
"""
import io, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firecrawl as FC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUERIES = [
    '"ReeWii Open Data" "16 tables"',
    '"ReeWii Open Data" "24 tables"',
    '"ReeWii Open Data" "275 rows"',
    '"ReeWii Open Data" v2.2.0',
    '"ReeWii Open Data" venv "v2.4.0"',
]
STALE = ["16 tables", "24 tables", "275 rows", "v2.2.0", "25290889", "16 datasets"]


def main():
    key = FC.load_key()
    print("key:", "yes" if key else "no(keyless)")
    out, seen = [], {}
    for q in QUERIES:
        r, err = FC.call("/v2/search", {"query": q, "limit": 5}, False, key)
        if err:
            print("  search ERR", q, err[:80]); continue
        for it in ((r.get("data") or {}).get("web") or []):
            u = it.get("url")
            if not u or u in seen:
                continue
            seen[u] = 1
            out.append({"query": q, "title": it.get("title"), "url": u,
                        "snippet": (it.get("description") or "")[:300]})
        print("  %-42s hits=%d" % (q, len((r.get("data") or {}).get("web") or [])))

    # 抓每条正文，判旧值是否仍在页面里
    for row in out:
        r, err = FC.call("/v2/scrape", {"url": row["url"], "formats": ["markdown"],
                                        "onlyMainContent": True}, False, key)
        if err:
            row["scrape_error"] = err[:120]
            continue
        md = ((r.get("data") or {}).get("markdown") or "")
        row["chars"] = len(md)
        row["stale_hits"] = sorted({s for s in STALE if s.lower() in md.lower()})
        row["has_current"] = ("2.4.0" in md) or ("25 tables" in md)
        time.sleep(1)

    with io.open(os.path.join(ROOT, "dist", "firecrawl_stale_sweep.json"), "w",
                 encoding="utf-8") as f:
        json.dump({"generated": time.strftime("%Y-%m-%d %H:%M"), "queries": QUERIES,
                   "rows": out}, f, ensure_ascii=False, indent=1)

    print("\n=== 命中 %d 条唯一 URL ===" % len(out))
    for row in out:
        print("- %-60s stale=%s current=%s" %
              (row["url"][:60], ",".join(row.get("stale_hits") or []) or "无",
               row.get("has_current")))


if __name__ == "__main__":
    main()
