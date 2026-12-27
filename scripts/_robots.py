# -*- utf-8 -*-
"""Print robots.txt and check AI crawler directives + sitemap line."""
import re, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 Chrome/121"
txt = op.open(urllib.request.Request("https://reewii.com/robots.txt?cb=%d" % int(time.time()), headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
print(txt)
print("---")
for bot in ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web", "PerplexityBot", "Google-Extended",
            "Applebot-Extended", "CCBot", "Bytespider", "Amazonbot", "Bingbot", "YandexBot", "Sitemap"]:
    print("%-18s %s" % (bot, "yes" if bot in txt else "no"))
