# -*- coding: utf-8 -*-
"""Measure what makes the homepage heavy: CSS / JS / inline SVG / base64 / nav links."""
import io, json, re, urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    r = urllib.request.urlopen(req, timeout=60)
    return r.read().decode("utf-8", "ignore")


for url, tag in [("https://reewii.com/", "home"), ("https://reewii.com/collections/dressers", "coll")]:
    try:
        h = get(url)
    except Exception as e:
        print(url, "ERR", e)
        continue
    total = len(h)
    styles = re.findall(r"<style[^>]*>(.*?)</style>", h, re.S)
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", h, re.S)
    ext_css = re.findall(r'<link[^>]+rel="stylesheet"[^>]*>', h)
    ext_js = re.findall(r'<script[^>]*\bsrc="([^"]+)"', h)
    svgs = re.findall(r"<svg.*?</svg>", h, re.S)
    b64 = re.findall(r"data:image/[a-z+]+;base64,[A-Za-z0-9+/=]+", h)
    links_int = re.findall(r'href="(?:https://reewii\.com)?/(?:collections|products|pages|blogs)[^"]*"', h)
    imgs = re.findall(r"<img[^>]+>", h)
    print("=" * 60)
    print(tag, url, "HTML chars:", total)
    print("  <style> blocks: %d, chars %d" % (len(styles), sum(len(s) for s in styles)))
    print("  inline <script>: %d, chars %d" % (len(scripts), sum(len(s) for s in scripts)))
    print("  external css links:", len(ext_css), "| external js files:", len(ext_js))
    print("  inline <svg>: %d, chars %d" % (len(svgs), sum(len(s) for s in svgs)))
    print("  base64 images: %d, chars %d" % (len(b64), sum(len(s) for s in b64)))
    print("  internal product/collection/page links:", len(links_int))
    print("  <img> tags:", len(imgs))
    biggest = sorted(((len(s), s[:90].replace("\n", " ")) for s in styles), reverse=True)[:3]
    for n, head in biggest:
        print("   style block %d chars :: %s" % (n, head))
    io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\%s_live.html" % tag,
            "w", encoding="utf-8").write(h)
