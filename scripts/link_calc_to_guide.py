# -*- utf-8 -*-
"""Append a link to the new guide at the end of the doorway calculator snippet."""
import io

P = "theme_snapshot/pdp/snippets__rw-door-calc.liquid"
t = io.open(P, encoding="utf-8").read()
if "will-it-fit-doorway-stair-elevator-checklist" in t:
    print("already linked"); raise SystemExit(0)
add = """
<p class="rwd-read">Full walkthrough: <a href="/blogs/all-about-home-decoration/will-it-fit-doorway-stair-elevator-checklist">the doorway, stair and elevator checklist</a> — how to measure the piece, then run the face, tilt and pivot-circle tests in order.</p>
"""
assert t.rstrip().endswith("</script>"), t[-40:]
t = t.rstrip() + "\n" + add
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("chars:", len(t))
