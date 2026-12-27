# -*- coding: utf-8 -*-
"""What is the actual readable text on home vs collection, and where does it sit?"""
import io, re
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"


def words(s):
    return len(re.findall(r"[A-Za-z][A-Za-z'-]+", s))


for tag in ("home", "coll"):
    h = io.open(r"%s\%s_live.html" % (BASE, tag), encoding="utf-8").read()
    head = re.search(r"<header.*?</header>", h, re.S)
    foot = re.search(r"<footer.*?</footer>", h, re.S)
    body = h
    for m in (head, foot):
        if m:
            body = body.replace(m.group(0), " ")
    body = re.sub(r"<(script|style|svg|template)[^>]*>.*?</\1>", " ", body, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", body)
    text = re.sub(r"&[a-z]+;", " ", text)
    text = re.sub(r"\s+", " ", text)
    print("=" * 60, tag)
    print("  main text words (no header/footer/script):", words(text))
    print("  main HTML chars (no header/footer):", len(body))
    if head:
        hs = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", " ", head.group(0), flags=re.S))
        print("  header words:", words(hs))
    # last 3000 chars of body text = tail boilerplate?
    print("  tail text sample:", text[-600:])
    # longest single text node
    nodes = sorted(((words(t), t.strip()[:120]) for t in re.findall(r">([^<>]{200,})<", h)), reverse=True)[:5]
    for n, t in nodes:
        print("    longtext %4d words :: %s" % (n, t))
