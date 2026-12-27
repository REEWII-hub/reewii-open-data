#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Sample reewii.com product pages and measure description length / duplication."""
import os
import re
import sys
import urllib.request

PROXY = "http://127.0.0.1:7890"
os.environ.setdefault("HTTPS_PROXY", PROXY)
os.environ.setdefault("HTTP_PROXY", PROXY)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

URLS = [
    "https://reewii.com/products/combination-model-gate-cabinet-with-shoe-cabinet-hang-shelf-mirror",
    "https://reewii.com/products/upholstered-armless-dining-chairs-with-metal-legs-set-of-2-black-white",
    "https://reewii.com/products/cream-white-teddy-rocking-armchair",
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")


def analyse(html):
    title = re.search(r"<title>(.*?)</title>", html, re.S)
    desc = re.search(r'<meta name="description" content="([^"]*)"', html)
    canon = re.search(r'<link rel="canonical" href="([^"]*)"', html)
    robots = re.search(r'<meta name="robots" content="([^"]*)"', html)
    # product description block (Shopify theme conventions)
    body = ""
    for pat in [r'<div class="product__description[^"]*"[^>]*>(.*?)</div>',
                r'<div class="rte"[^>]*>(.*?)</div>']:
        m = re.search(pat, html, re.S)
        if m:
            body = m.group(1)
            break
    text = re.sub(r"<[^>]+>", " ", body)
    words = len(re.findall(r"[A-Za-z0-9']+", text))
    return {
        "title": (title.group(1).strip()[:90] if title else ""),
        "desc_len": len(desc.group(1)) if desc else 0,
        "canonical": canon.group(1) if canon else "",
        "robots": robots.group(1) if robots else "",
        "desc_words": words,
    }


if __name__ == "__main__":
    for u in URLS:
        try:
            info = analyse(get(u))
        except Exception as exc:  # noqa: BLE001
            print("ERR", u, exc)
            continue
        print("-" * 70)
        print("URL      ", u)
        print("TITLE    ", info["title"])
        print("METADESC ", info["desc_len"], "chars")
        print("ROBOTS   ", info["robots"] or "(none)")
        print("CANONICAL", info["canonical"])
        print("BODY     ", info["desc_words"], "words")
