# -*- coding: utf-8 -*-
"""解析 GA4 着陆页 CSV（来源/媒介含 chatgpt，11/22-12/19），做 AI 落点结构分析。"""
import io, csv, re, os

SRC = os.path.expanduser(r"~\Downloads\着陆页_着陆页.csv")
raw = io.open(SRC, encoding="utf-8-sig").read().splitlines()
start = next(i for i, l in enumerate(raw) if l.startswith("着陆页,"))
rows = list(csv.DictReader(raw[start:]))
print("columns:", list(rows[0].keys()) if rows else None)

# GA4 导出字段名（中文界面）
def num(s):
    if s is None:
        return 0
    s = s.strip().replace(",", "").replace("$", "").replace("%", "")
    m = re.match(r"^-?\d+(\.\d+)?", s)
    return float(m.group(0)) if m else 0.0


norm = []
for r in rows:
    lp = r.get("着陆页") or r.get("着陆页路径") or ""
    norm.append({
        "lp": lp,
        "sessions": num(r.get("会话数")),
        "engaged": num(r.get("活跃用户")),
        "dur": r.get("在线会话平均互动时长", ""),
        "key": num(r.get("关键事件数 所有事件") or r.get("关键事件数")),
        "rev": num(r.get("总收入")),
        "rate": r.get("会话关键事件率 所有事件", ""),
    })
norm.sort(key=lambda x: -x["sessions"])
tot = sum(x["sessions"] for x in norm)
tot_rev = sum(x["rev"] for x in norm)
print("landing pages=%d total_sessions=%d total_rev=%.2f" % (len(norm), tot, tot_rev))


def kind(p):
    if p in ("(not set)", ""):
        return "not_set"
    if p == "/":
        return "home"
    if p.startswith("/collections/") and "/products/" in p:
        return "pdp_in_collection"
    if p.startswith("/collections/"):
        return "collection"
    if p.startswith("/products/"):
        return "product"
    if p.startswith("/pages/"):
        return "page"
    if p.startswith("/blogs/"):
        return "blog"
    return "other"


agg = {}
for x in norm:
    k = kind(x["lp"])
    a = agg.setdefault(k, {"n": 0, "s": 0, "rev": 0.0, "key": 0.0})
    a["n"] += 1
    a["s"] += x["sessions"]
    a["rev"] += x["rev"]
    a["key"] += x["key"]
print("\n== 按页面类型")
for k, a in sorted(agg.items(), key=lambda kv: -kv[1]["s"]):
    print("%-20s pages=%-5d sessions=%-6d (%5.1f%%)  rev=$%-9.2f key=%.0f" % (
        k, a["n"], a["s"], 100.0 * a["s"] / tot, a["rev"], a["key"]))

top = norm[:30]
print("\n== Top 30 着陆页")
cum = 0
for i, x in enumerate(top, 1):
    cum += x["sessions"]
    print("%2d %-88s %4d %5.1f%%  rev=$%-8.2f key=%.0f" % (
        i, x["lp"][:88], x["sessions"], 100.0 * x["sessions"] / tot, x["rev"], x["key"]))

for k in (10, 20, 50, 100):
    s = sum(x["sessions"] for x in norm[:k])
    print("top%-4d sessions share: %.1f%%" % (k, 100.0 * s / tot))
zero = [x for x in norm if x["sessions"] <= 2]
print("pages with <=2 sessions: %d (%.1f%% of pages)" % (len(zero), 100.0 * len(zero) / len(norm)))

out = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-ga4-ai-landing-pages-2026-12-20.csv"
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["rank", "landing_page", "type", "sessions", "share_pct", "revenue", "key_events", "avg_duration", "key_rate"])
    for i, x in enumerate(norm, 1):
        w.writerow([i, x["lp"], kind(x["lp"]), int(x["sessions"]), round(100.0 * x["sessions"] / tot, 2),
                    round(x["rev"], 2), x["key"], x["dur"], x["rate"]])
print("\nwrote", out)
