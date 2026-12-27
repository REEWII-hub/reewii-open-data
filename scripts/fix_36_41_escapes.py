# -*- coding: utf-8 -*-
"""Repair escape-sequence damage in the freshly appended §36.41 block."""
import io

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
s = io.open(p, encoding="utf-8").read()

fixes = [
    ("scriptserify_copy_and_fix_seo.py", "scripts\\verify_copy_and_fix_seo.py"),
    ("scriptsudit_remaining_thin.py", "scripts\\audit_remaining_thin.py"),
    ("scriptsudit_meta_coverage.py", "scripts\\audit_meta_coverage.py"),
    ("`dist\thin_collection_copy_plan.json`", "`dist\\thin_collection_copy_plan.json`"),
    ("`dist\thin_collections_remaining.json`", "`dist\\thin_collections_remaining.json`"),
    ("`dist\thin_collection_samples.json`", "`dist\\thin_collection_samples.json`"),
    ("`dist\seo_backfill_plan.json`", "`dist\\seo_backfill_plan.json`"),
    ("`dist세", "`dist\\"),
]
for a, b in fixes:
    s = s.replace(a, b)

io.open(p, "w", encoding="utf-8").write(s)
tail = s[-900:]
print(tail)
