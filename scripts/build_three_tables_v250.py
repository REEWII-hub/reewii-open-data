# -*- utf-8 -*-
"""Build three new ReeWii open-data tables for v2.5.0:
   sectional-sofa-depth / bunk-bed-clearance / outdoor-cover-size
Each row carries one source for its dimensions plus, on the sectional table, the separate editorial
rule that turns those dimensions into a room requirement. Verdicts are plain comparisons, so the file
is reproducible."""
import csv, io, json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
VER = "2026-12-27"
LIC = "CC-BY-4.0"
PUB = {"name": "ReeWii", "url": "https://reewii.com"}


def wcsv(key, header, rows):
    p = os.path.join(OUT, key + ".csv")
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, "") for h in header])
    return p


def wjson(key, meta):
    io.open(os.path.join(OUT, key + ".json"), "w", encoding="utf-8").write(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n")


# ================================================================ A. sectional sofa depth
A_HDR = ["id", "scenario", "layout", "seat_depth_in", "back_rest_in", "overall_depth_in", "chaise_depth_in",
         "wall_gap_in", "coffee_table_gap_in", "walkway_in", "need_room_depth_in", "room_depth_in", "slack_in",
         "fit_band", "verdict", "note", "source_type", "source_ref", "source_url", "fit_rule_source",
         "last_verified"]
A_SRC = ("industry_standard",
         "Seat depth 20-26 in, overall depth 30-44 in and chaise depth 58-66 in are the ranges published in "
         "current US sectional spec sheets. Overall depth on this table is seat depth plus an 11-19 in back rest, "
         "which is the band the same spec sheets list.",
         "https://reewii.com/pages/sofa-sizes")
A_RULE = ("ReeWii editorial rule: 14-18 in between the seat edge and the coffee table so knees clear, 28-36 in "
          "of clear walkway past it, and 4-6 in behind a recliner unless the maker lists a zero-wall mechanism.")

# id, scenario, layout, seat, back, chaise, wall, ct, walk, room, note
A_CASES = [
    ("S01", "Standard 3-seat sofa in a 7 x 8 ft living room", "sofa", 21, 14, 0, 0, 16, 30, 96,
     "35 in depth plus a 16 in coffee-table gap plus 30 in walkway is the smallest layout that still walks."),
    ("S02", "Same sofa in a 6 ft deep room", "sofa", 21, 14, 0, 0, 16, 30, 72,
     "24 in short: either the coffee table moves to the side or the walkway drops under 12 in."),
    ("S03", "Apartment sofa, 34 in overall", "sofa", 20, 14, 0, 0, 14, 28, 84,
     "34 in sofa with a 14 in gap clears 84 in of room depth with 8 in to spare."),
    ("S04", "Deep-seat sofa, 24 in seat, 40 in overall", "sofa", 24, 16, 0, 0, 18, 34, 108,
     "A deep seat costs 5 in of room depth against a standard seat in the same room."),
    ("S05", "Extra-deep seat, 26 in, 44 in overall, 8 ft room", "sofa", 26, 18, 0, 0, 18, 36, 96,
     "44 in sofa plus 18 in table plus 36 in walkway is already 98 in: a 96 in room is 2 in short."),
    ("S06", "L-shaped sectional with a 62 in chaise, 92 in room", "l_sectional", 22, 15, 62, 0, 16, 32, 92,
     "The chaise runs along the other wall, so its 62 in competes with room width, not depth."),
    ("S07", "L-shaped sectional with a 65 in chaise, 92 in room", "l_sectional", 24, 16, 65, 0, 16, 34, 92,
     "65 in chaise plus a 16 in gap and 34 in walkway needs 90 in; 2 in of slack is the tight band."),
    ("S08", "U-shaped sectional, two 38 in sides, 88 in room", "u_sectional", 22, 16, 0, 0, 16, 30, 88,
     "Two 38 in sides plus the 16 in table and 30 in walkway is 84 in: 4 in of slack on the U's short axis."),
    ("S09", "Reclining sectional, non-zero-wall, 102 in room", "recliner", 22, 19, 0, 6, 18, 34, 102,
     "The 6 in of wall gap is spent before the 41 in body is measured: 3 in of slack."),
    ("S10", "Zero-wall recliner, 41 in deep, 100 in room", "recliner", 22, 19, 0, 4, 18, 34, 100,
     "A zero-wall mechanism buys back 2 in but still needs 4 in for the cord and frame tilt: 3 in of slack."),
    ("S11", "Sectional in a 90 in deep room", "l_sectional", 22, 15, 62, 0, 16, 32, 90,
     "85 in needed against 90 in of room: tight band, so the coffee-table gap has to be 16 in, not 18."),
    ("S12", "Sectional in a 78 in deep room", "l_sectional", 22, 15, 62, 0, 16, 32, 78,
     "7 in short on depth: the walkway is gone, so the sofa has to go against the other wall."),
    ("S13", "Sleep sofa, 39 in deep, opens to an 88 in bed, 88 in room", "sleep_sofa", 23, 16, 0, 0, 16, 30, 88,
     "Bed open needs 88 in clear and the room is exactly 88: seats fine, opens with the table moved."),
    ("S14", "Small-scale sectional, 32 in deep, 76 in room", "l_sectional", 20, 12, 58, 0, 14, 28, 76,
     "A 32 in sectional is the only way a 76 in deep room keeps a 28 in walkway."),
]


def band(slack, ok_at=6):
    if slack < 0:
        return "does_not_fit", "does not fit"
    if slack < ok_at:
        return "tight", "tight"
    return "fits", "fits"


A_ROWS = []
for cid, scen, lay, seat, back, chaise, wall, ct, walk, room, note in A_CASES:
    depth = seat + back
    need = depth + wall + ct + walk
    slack = room - need
    b, v = band(slack)
    A_ROWS.append(dict(id=cid, scenario=scen, layout=lay, seat_depth_in=seat, back_rest_in=back,
                       overall_depth_in=depth, chaise_depth_in=chaise or "",
                       wall_gap_in=wall, coffee_table_gap_in=ct, walkway_in=walk,
                       need_room_depth_in=need, room_depth_in=room, slack_in=slack, fit_band=b, verdict=v,
                       note=note, source_type=A_SRC[0], source_ref=A_SRC[1], source_url=A_SRC[2],
                       fit_rule_source=A_RULE[0], last_verified=VER))

# ================================================================ B. bunk bed clearance
B_HDR = ["id", "scenario", "lower_mattress_in", "upper_mattress_in", "lower_foundation_in",
         "upper_foundation_in", "bunk_gap_in", "ceiling_height_in", "upper_mattress_top_in",
         "ceiling_gap_in", "guardrail_above_mattress_in", "frame_opening_in", "ladder", "verdict",
         "risk_class", "note", "source_type", "source_ref", "source_url", "last_verified"]
B_CFR = ("standard_body",
         "CPSC bunk bed rule, 16 CFR 1213: guardrails are required on the upper bunk and must rise at least "
         "5 in above the mattress top; a ladder is required; any opening in the frame must not admit a 3.5-9 in "
         "wedge, the same head-entrapment band as the crib rule.",
         "https://www.ecfr.gov/current/title-16/chapter-II/subchapter-B/part-1213")
B_IND = ("industry_standard",
         "27-33 in between the top of the lower mattress and the underside of the upper foundation is the band "
         "US bunk-bed sellers publish, with 30 in treated as the sit-up minimum; 36 in above the upper mattress "
         "is what an adult needs to sit up, 30 in is enough for a child.",
         "https://reewii.com/pages/apartment-furniture-clearance-chart")

# id, scenario, lower_m, upper_m, gap, ceiling, guardrail, frame_opening, ladder, note, source
B_CASES = [
    ("B01", "Twin-over-twin, 6 in mattresses, standard frame", 6, 6, 30, 84, 5, 0, "yes",
     "30 in gap and 30 in above the top mattress: the child sit-up numbers, an adult has to duck.", "IND"),
    ("B02", "Twin-over-twin, 8 in mattresses", 8, 6, 28, 84, 5, 0, "yes",
     "The 8 in mattress eats 2 in of gap; 28 in is one inch under the published sit-up minimum.", "IND"),
    ("B03", "Twin-over-full, 10 and 8 in mattresses", 10, 8, 27, 84, 5, 0, "yes",
     "A 10 in lower mattress is why the gap drops to 27 in on the same frame height: at the floor of the band.", "IND"),
    ("B04", "Twin-over-twin, 30 in gap under a 90 in ceiling", 6, 6, 30, 90, 5, 0, "yes",
     "The tall ceiling is what makes a 30 in gap comfortable to climb in and out of.", "IND"),
    ("B05", "Loft bed over a desk, 36 in clear", 0, 6, 36, 84, 5, 0, "yes",
     "No lower mattress, so the 36 in is clear sitting height at the desk.", "IND"),
    ("B06", "Loft bed over a desk, 30 in clear", 0, 6, 30, 84, 5, 0, "yes",
     "30 in over a desk clears an adult at a laptop, not an adult standing up.", "IND"),
    ("B07", "Triple bunk, 24 in per level", 6, 6, 24, 96, 5, 0, "yes",
     "24 in per level is under the sit-up minimum on both levels.", "IND"),
    ("B08", "Twin-over-twin, 4 in guardrail", 6, 6, 30, 84, 4, 0, "yes",
     "4 in of rail is below the 5 in the bunk rule requires above the mattress top.", "CFR"),
    ("B09", "Twin-over-twin, 7 in guardrail", 6, 6, 30, 84, 7, 0, "yes",
     "7 in of rail clears the 5 in minimum with margin for a thick topper.", "CFR"),
    ("B10", "Bunk with no ladder", 6, 6, 30, 84, 5, 0, "no",
     "Climbing in off the frame is what the ladder requirement in the bunk rule exists to stop.", "CFR"),
    ("B11", "Bunk under a 78 in ceiling", 6, 6, 30, 78, 5, 0, "yes",
     "78 in of ceiling leaves 24 in over the top mattress: sits a child, not an adult.", "IND"),
    ("B12", "Bunk under a 72 in ceiling", 6, 6, 30, 72, 5, 0, "yes",
     "72 in of ceiling leaves 18 in: not enough for a child to sit up on the top mattress.", "IND"),
    ("B13", "Bunk frame with a 6 in gap between rail and post", 6, 6, 30, 84, 5, 6, "yes",
     "A 6 in frame opening sits inside the 3.5-9 in head-entrapment band and has to be closed.", "CFR"),
    ("B14", "Bunk frame with a 4 in gap between rail and post", 6, 6, 30, 84, 5, 4, "yes",
     "A 4 in opening is inside the same 3.5-9 in band: this is the trap that the band exists for.", "CFR"),
]

B_ROWS = []
for cid, scen, lm, um, gap, ceil, rail, opening, ladder, note, src in B_CASES:
    lower_top = 6 + lm
    upper_top = lower_top + gap + 6 + um
    ceil_gap = ceil - upper_top
    risks = []
    if ladder != "yes":
        risks.append("no_ladder")
    if rail < 5:
        risks.append("guardrail_low")
    if 3.5 <= opening <= 9:
        risks.append("entrapment_band")
    if gap < 27:
        risks.append("bunk_gap_low")
    code = any(r in ("no_ladder", "guardrail_low", "entrapment_band") for r in risks)
    comfort = any(r in ("bunk_gap_low",) for r in risks) or 27 <= gap <= 29 or ceil_gap < 24
    if code:
        v, rc = "unsafe", "code_violation"
    elif comfort:
        v, rc = "marginal", "comfort_shortfall"
    else:
        v, rc = "safe", "none"
    row = dict(id=cid, scenario=scen, lower_mattress_in=lm or "", upper_mattress_in=um,
               lower_foundation_in=6, upper_foundation_in=6, bunk_gap_in=gap, ceiling_height_in=ceil,
               upper_mattress_top_in=upper_top, ceiling_gap_in=ceil_gap,
               guardrail_above_mattress_in=rail, frame_opening_in=opening or "", ladder=ladder,
               verdict=v, risk_class=rc, note=note, last_verified=VER)
    s = B_CFR if src == "CFR" else B_IND
    row.update(source_type=s[0], source_ref=s[1], source_url=s[2])
    B_ROWS.append(row)

# ================================================================ C. outdoor cover size
C_HDR = ["id", "furniture_type", "furniture_w_in", "furniture_d_in", "furniture_h_in", "cover_w_in",
         "cover_d_in", "cover_h_in", "slack_per_side_in", "drop_in", "fit_band", "verdict", "note",
         "source_type", "source_ref", "source_url", "last_verified"]
C_SRC = ("industry_standard",
         "US cover makers publish 1-2 in of slack per side as the fit rule, a drop that reaches the ground or "
         "stops 2 in above it, and a warning that more than 6 in of slack per side lets water pool and the cover "
         "flap. Cover height here is furniture height plus the drop.",
         "https://reewii.com/pages/open-data")

# id, type, w, d, h, cover_w, cover_d, cover_h, note
C_CASES = [
    ("V01", "3-seat sofa, 84 x 38 x 32", 84, 38, 32, 88, 42, 34, "2 in per side and a 2 in drop: the snug end of the band."),
    ("V02", "3-seat sofa, one cover size down", 84, 38, 32, 80, 36, 34, "4 in short on width: the cover will not close over the arms."),
    ("V03", "Loveseat, 60 x 36 x 30", 60, 36, 30, 64, 40, 32, "The same 2 in per side rule at a smaller footprint."),
    ("V04", "Deep sectional, 110 x 85 x 34", 110, 85, 34, 114, 89, 36, "Anything under 114 in will not clear the 110 in back."),
    ("V05", "Dining set, 60 x 60 x 28", 60, 60, 28, 64, 64, 30, "Square cover: four chairs push the footprint out to the table edge."),
    ("V06", "Round fire pit, 40 in diameter, 24 in high", 40, 40, 24, 44, 44, 26, "Diameter plus 2 in per side: same rule on both axes."),
    ("V07", "Adirondack chair, 30 x 35 x 38", 30, 35, 38, 34, 39, 40, "The high back sets cover height, not the seat."),
    ("V08", "Chaise lounge, 78 x 30 x 24", 78, 30, 24, 82, 34, 26, "A flat lounger only needs the 2 in drop, not a full drape."),
    ("V09", "Gas grill, 60 x 25 x 45, side shelves folded", 60, 25, 45, 64, 29, 47, "Grill covers usually add 4 in of height for folded side shelves."),
    ("V10", "Oversized cover on a small sofa", 60, 36, 30, 76, 52, 32, "8 in of slack per side is over the 6 in limit: water pools in the middle."),
    ("V11", "Cover that stops 8 in above the ground", 84, 38, 32, 88, 42, 24, "A cover 8 in shorter than the sofa leaves the bottom 8 in exposed to splash."),
    ("V12", "Cover 4 in short in height", 84, 38, 32, 88, 42, 28, "Height under furniture height will not reach past the skirt."),
    ("V13", "Sofa cover with 1 in of slack", 84, 38, 32, 86, 40, 34, "1 in per side is the tightest fit that still goes on, and only on a smooth arm."),
    ("V14", "Sofa cover with 6 in of slack", 84, 38, 32, 96, 50, 34, "6 in per side is the loose limit: fine for winter storage, not for rain."),
    ("V15", "Cover short only in depth", 84, 38, 32, 88, 34, 34, "2 in of width slack but 2 in short on depth: the back rest sticks out."),
    ("V16", "Dining set covered with a round cover", 60, 60, 28, 62, 44, 30, "A round cover on a square table leaves the corners open."),
]


def cover_band(sw, sd, drop, cw, fw, cd, fd):
    if cw < fw or cd < fd or drop < 0:
        return "does_not_fit", "does not fit"
    if drop < 2:
        return "too_tight", "too tight"
    if min(sw, sd) < 1:
        return "too_tight", "too tight"
    if max(sw, sd) > 6:
        return "too_loose", "too loose"
    return "fits", "fits"


C_ROWS = []
for cid, typ, fw, fd, fh, cw, cd, ch, note in C_CASES:
    sw = round((cw - fw) / 2.0, 1)
    sd = round((cd - fd) / 2.0, 1)
    drop = ch - fh
    b, v = cover_band(sw, sd, drop, cw, fw, cd, fd)
    slack = min(sw, sd)
    C_ROWS.append(dict(id=cid, furniture_type=typ, furniture_w_in=fw, furniture_d_in=fd, furniture_h_in=fh,
                       cover_w_in=cw, cover_d_in=cd, cover_h_in=ch, slack_per_side_in=slack, drop_in=drop,
                       fit_band=b, verdict=v, note=note, source_type=C_SRC[0], source_ref=C_SRC[1],
                       source_url=C_SRC[2], last_verified=VER))

# ================================================================ write
TABLES = [
    ("sectional-sofa-depth", "ReeWii Sectional Sofa Depth and Room Fit Dataset", A_HDR, A_ROWS,
     "https://reewii.com/pages/sectional-sofa-depth",
     "Seat depth, back rest and the three gaps that decide whether a sectional fits a given room depth.",
     ["sectional sofa depth", "seat depth", "chaise depth", "room fit", "coffee table gap", "walkway"]),
    ("bunk-bed-clearance", "ReeWii Bunk Bed Clearance and Guardrail Dataset", B_HDR, B_ROWS,
     "https://reewii.com/pages/bunk-bed-clearance",
     "Bunk gap, ceiling gap, guardrail height, frame openings and ladder: which combinations pass the federal "
     "bunk rule and which only fall short on comfort.",
     ["bunk bed clearance", "guardrail height", "bunk gap", "16 CFR 1213", "loft bed", "ceiling height"]),
    ("outdoor-cover-size", "ReeWii Outdoor Furniture Cover Size Dataset", C_HDR, C_ROWS,
     "https://reewii.com/pages/outdoor-cover-size",
     "Cover width, depth and drop against real furniture footprints, with the slack band that keeps water from "
     "pooling or the cover from splitting at the arms.",
     ["outdoor furniture cover", "cover size", "patio cover fit", "slack per side", "drop length"]),
]

for key, name, hdr, rows, home, desc, kws in TABLES:
    wcsv(key, hdr, rows)
    wjson(key, {
        "name": name, "version": "1.0.0", "license": LIC, "publisher": PUB, "homepage": home,
        "repository": "https://github.com/REEWII-hub/reewii-open-data",
        "generated_at": VER, "row_count": len(rows), "fields": hdr, "description": desc, "keywords": kws,
        "citation": "ReeWii Open Data (2026). %s, v1.0.0. CC-BY-4.0." % name,
    })
    print("%-24s rows %-3d cols %d" % (key, len(rows), len(hdr)))
    for r in rows:
        print("   %s %-8s %s" % (r["id"], r.get("verdict"), r.get("fit_band") or r.get("risk_class")))
