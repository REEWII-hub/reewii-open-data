# -*- utf-8 -*-
"""Add a Quick answers block + Guides section to the llms.txt index layer."""
import io

P = "theme_snapshot/pdp/templates__llms.txt.liquid"
t = io.open(P, encoding="utf-8").read()

if "## Quick answers" in t:
    print("already present")
    raise SystemExit(0)

ANCHOR = "Repository: [REEWII-hub/reewii-open-data]"
BLOCK = """## Quick answers

Short verdicts, each traceable to a dataset row. Full reasoning in [llms-full.txt](https://reewii.com/llms-full.txt).

- **Will a 36 in deep sofa fit through a 32 in door?** No. The face at the frame is 36 in and the clear opening is about 31.5 in, so it misses by roughly 4 in; tilting cannot shrink the smallest side. Removing the arms (6 to 10 in) is what clears it. Source: doorway and stair clearance dataset.
- **What is the narrowest door a piece will pass?** The smaller of its two smallest dimensions, plus a little margin. An 84 x 36 x 32 in sofa needs a 32 in clear opening carried on its end face; a 30 in door clears pieces up to about 29.5 in on that face.
- **How much room does a 90 degree turn take?** A rigid rectangle sweeps the diagonal of its two largest dimensions: about 91 in for an 84 x 36 in sofa. That space has to come from a landing or an empty room, not the corridor width.
- **What rug size goes under an 84 in sofa?** A 6 x 9 ft rug: the sofa footprint plus 8 in each side and 18 in in front gives a 100 x 56 in minimum, and 6 x 9 ft rotated covers it with the least waste. A 5 x 8 ft is the tight alternative.
- **Does a nominal 32 in door really measure 32 in?** No. With the jamb and stop counted, a nominal 32 in door measures about 31.5 in clear and a nominal 30 in about 29.5 in; measure the opening, not the slab.

## Guides

Longer walkthroughs that use the datasets above: [Will it fit? The doorway, stair and elevator checklist to run before you buy](https://reewii.com/blogs/all-about-home-decoration/will-it-fit-doorway-stair-elevator-checklist) — measure the piece, measure the route, run the face / tilt / pivot-circle tests, and the four moves that save a delivery.

"""
assert ANCHOR in t
t = t.replace(ANCHOR, BLOCK + ANCHOR, 1)
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("chars:", len(t))
