# -*- coding: utf-8 -*-
"""看 robots.txt 里各家 AI 爬虫的规则：哪些被 Disallow: /，哪些放行。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
txt = OP.open(urllib.request.Request("https://reewii.com/robots.txt?v=1", headers=UA),
              timeout=60).read().decode("utf-8", "ignore")

BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web", "anthropic-ai",
        "PerplexityBot", "Perplexity-User", "Google-Extended", "Googlebot", "bingbot",
        "meta-externalagent", "FacebookBot", "Bytespider", "CCBot", "Applebot", "Applebot-Extended",
        "Amazonbot", "DuckDuckBot", "YandexBot", "cohere-ai", "Diffbot", "omgilibot", "ImagesiftBot",
        "Timpibot", "YouBot", "PetalBot", "Baiduspider", "AI2Bot"]

print("robots.txt 总长:", len(txt), "行数:", txt.count("\n"))
cur = None
rules = {}
for line in txt.splitlines():
    s = line.strip()
    if not s or s.startswith("#"):
        continue
    m = re.match(r"(?i)user-agent:\s*(.+)$", s)
    if m:
        cur = m.group(1).strip()
        rules.setdefault(cur, [])
        continue
    if cur and re.match(r"(?i)(allow|disallow):", s):
        rules[cur].append(s)

print("\n--- 全站通配 ---")
print("\n".join("   " + r for r in rules.get("*", [])[:20]))

print("\n--- AI / 搜索引擎相关 UA ---")
for b in BOTS:
    hit = [k for k in rules if k.lower() == b.lower()]
    if hit:
        print("%-20s -> %s" % (b, "; ".join(rules[hit[0]]) or "(无规则)"))
    else:
        print("%-20s -> 未单独列出（走 * 规则）" % b)

print("\n--- 所有单独 UA 段 ---")
for k in rules:
    if k != "*":
        print("  %-24s %s" % (k, "; ".join(rules[k])[:110]))
