# -*- coding: utf-8 -*-
"""GEO 抓取准入体检：AI 爬虫是否被 robots.txt 拦住 + llms.txt/agents.md 是否可读。

AI 引擎能不能引用你，第一关是它能不能抓。GPTBot / ClaudeBot / PerplexityBot /
Google-Extended / CCBot / BingBot 任一被 Disallow 就等于 GEO 通道关闭。
"""
import re
import urllib.request

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web",
        "PerplexityBot", "Perplexity-User", "Google-Extended", "CCBot", "BingBot",
        "Amazonbot", "Applebot-Extended", "meta-externalagent", "Bytespider"]


def fetch(url, timeout=40):
    try:
        r = CLEAN.open(urllib.request.Request(url, headers=UA), timeout=timeout)
        return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, "", dict(e.headers)
    except Exception as e:
        return None, str(e), {}


st, txt, hd = fetch("https://reewii.com/robots.txt")
print("robots.txt  status=%s  bytes=%d  type=%s" % (st, len(txt), hd.get("Content-Type", "?")))
for line in txt.splitlines():
    print("   ", line)
print()

# 逐 bot 判定：该 bot 的 UA 会被哪一组规则命中
groups = []  # [(agents, rules[(directive, path)])]
cur = None
for raw in txt.splitlines():
    s = raw.split("#")[0].strip()
    if not s:
        continue
    low = s.lower()
    if low.startswith("user-agent:"):
        agent = s.split(":", 1)[1].strip()
        if cur is None or cur["rules"]:
            cur = {"agents": [], "rules": []}
            groups.append(cur)
        cur["agents"].append(agent)
    elif ":" in s and cur is not None:
        d, v = s.split(":", 1)
        cur["rules"].append((d.strip().lower(), v.strip()))

print("robots groups: %d" % len(groups))
print()
print("%-20s %-8s %s" % ("bot", "verdict", "matched rule"))
for bot in BOTS:
    matched = []
    for g in groups:
        if any(a == "*" or a.lower() == bot.lower() for a in g["agents"]):
            specific = any(a.lower() == bot.lower() for a in g["agents"])
            matched.append((specific, g))
    if not matched:
        print("%-20s %-8s %s" % (bot, "ALLOW", "no group -> default allow"))
        continue
    # 具体 UA 组优先于 *
    matched.sort(key=lambda x: (not x[0],))
    g = matched[0][1]
    dis = [p for d, p in g["rules"] if d == "disallow" and p]
    block_all = any(p == "/" for p in dis)
    print("%-20s %-8s %s" % (bot, "BLOCKED" if block_all else "ALLOW",
                             ("Disallow: " + ", ".join(dis[:4])) if dis else "no disallow"))

print()
for path in ("/llms.txt", "/agents.md", "/sitemap.xml"):
    st, body, hd = fetch("https://reewii.com" + path)
    print("%-14s status=%s bytes=%d type=%s" % (path, st, len(body), hd.get("Content-Type", "?")))
    if st == 200 and body:
        print("     head: %s" % body[:110].replace("\n", " | "))
