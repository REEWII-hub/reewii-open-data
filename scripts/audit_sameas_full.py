# -*- coding: utf-8 -*-
"""Audit live JSON-LD: every @type on key pages, and the full sameAs arrays."""
import json, re, urllib.request

PROXY = "http://127.0.0.1:7890"


def opener(proxy):
    if proxy:
        return urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    return urllib.request.build_opener()


def get(u, op):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
                                           "Cache-Control": "no-cache"})
    with op.open(r, timeout=90) as resp:
        return resp.read().decode("utf-8", "replace")


def walk(node, out):
    if isinstance(node, list):
        for n in node:
            walk(n, out)
    elif isinstance(node, dict):
        t = node.get("@type")
        if t:
            out.append(node)
        if "@graph" in node:
            walk(node["@graph"], out)


def audit(url, op):
    h = get(url, op)
    blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h, re.S)
    nodes = []
    for b in blocks:
        try:
            walk(json.loads(b), nodes)
        except Exception:
            pass
    print("\n===", url, "| chars", len(h), "| jsonld blocks", len(blocks), "| nodes", len(nodes))
    seen = {}
    for n in nodes:
        t = n.get("@type")
        seen[str(t)] = seen.get(str(t), 0) + 1
    print("   types:", seen)
    for n in nodes:
        if str(n.get("@type")) in ("Organization", "Person", "WebSite"):
            sa = n.get("sameAs") or []
            print("   [%s] %s | sameAs %d" % (n.get("@type"), n.get("name") or n.get("url"), len(sa)))
            for s in sa:
                print("        ", s)
    return h


for proxy in (None, PROXY):
    try:
        op = opener(proxy)
        audit("https://reewii.com/", op)
        break
    except Exception as e:
        print("fail via", proxy, "->", type(e).__name__, e)

op = opener(None)
audit("https://reewii.com/pages/open-data", op)
