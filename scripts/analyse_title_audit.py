# -*- coding: utf-8 -*-
"""Re-analyse the audit: leading-quote residue, over-long SEO titles, long titles."""
import io, json, re

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
aud = json.load(io.open(BASE + r"\dist\product_title_audit.json", encoding="utf-8"))

LEAD = re.compile(r'^[\s"\'“”‘’`«»]+')
lead = [p for p in aud["issues"]["quote"] if LEAD.match(p["title"])]
print("titles starting with a quote char:", len(lead))
for p in lead[:20]:
    print("   %-34s %r" % (p["handle"][:34], p["title"][:70]))

print("\nSEO titles > 70 chars:", len(aud["issues"]["seo_title_70"]))
for p in aud["issues"]["seo_title_70"][:5]:
    print("   %-30s %d  %s" % (p["handle"][:30], len(p["seo_title"] or ""), (p["seo_title"] or "")[:90]))

lt = sorted(aud["issues"]["long_title"], key=lambda p: -len(p["title"]))
print("\nproduct titles > 130 chars:", len(lt))
for p in lt[:8]:
    print("   %3d %-28s %s" % (len(p["title"]), p["handle"][:28], p["title"][:70]))

print("\ntop duplicate title groups:")
for t, c in aud["dup_groups"][:12]:
    print("   %2d  %s" % (c, t[:80]))
