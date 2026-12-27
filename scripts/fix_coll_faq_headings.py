# -*- utf-8 -*-
"""Fix mismatched FAQ headings baked into collection template JSON files."""
import io, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")

# template file -> (wrong heading, right heading)
FIX = {
    "templates/collection.outdoor.json": ("FAQ For\\u00a0Home Office", "FAQ For\\u00a0Outdoor"),
    "templates/collection.bedroom-furniture.json": ("FAQ For Living Room Furniture", "FAQ For Bedroom Furniture"),
    "templates/collection.kitchen.json": ("FAQ For Home & Kitchen Cleaning", "FAQ For Kitchen"),
}

for tpl, (wrong, right) in FIX.items():
    fn = tpl.replace("/", "__")
    p = os.path.join(SNAP, fn)
    if not os.path.exists(p):
        sys.stdout.write("pull %s\n" % tpl)
        subprocess.check_call([sys.executable, os.path.join(ROOT, "scripts", "_pull_theme_file.py"), tpl], cwd=ROOT)
    t = io.open(p, encoding="utf-8").read()
    # try both escaped and real NBSP forms
    forms = [wrong]
    if "\\u00a0" in wrong:
        forms.append(wrong.replace("\\u00a0", "\u00a0"))
    hit = False
    for f in forms:
        if f in t:
            t = t.replace(f, right.replace("\\u00a0", "\u00a0") if f != wrong else right)
            hit = True
            break
    if not hit:
        sys.stdout.write("no hit: %s -- check file\n" % tpl)
        continue
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    sys.stdout.write("fixed %s -> %s\n" % (tpl, right))
