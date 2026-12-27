# -*- utf-8 -*-
"""Register the three new v2.5.0 tables in datasets.json (25 -> 28)."""
import io, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(ROOT, "datasets.json")
d = json.loads(io.open(P, encoding="utf-8").read())


def ent(key, name, home, numeric, required, extra_src):
    st = {"code": "US accessibility code, quoted with section number",
          "standard_body": "US federal regulation, quoted with CFR part",
          "industry_standard": "Published US retail spec ranges, quoted from current maker spec sheets",
          "reewii_standard": "ReeWii editorial standard, our own measurement-based rule. Not a code requirement."}
    st.update(extra_src)
    return {"key": key, "version": "1.0.0", "name": name, "homepage": home, "numeric": numeric,
            "required": required, "needs_url": ["code", "standard_body"], "source_types": st}


NEW = [
    ent("sectional-sofa-depth", "ReeWii Sectional Sofa Depth and Room Fit Dataset",
        "https://reewii.com/pages/sectional-sofa-depth",
        ["seat_depth_in", "back_rest_in", "overall_depth_in", "chaise_depth_in", "wall_gap_in",
         "coffee_table_gap_in", "walkway_in", "need_room_depth_in", "room_depth_in", "slack_in"],
        ["id", "scenario", "layout", "seat_depth_in", "back_rest_in", "overall_depth_in", "need_room_depth_in",
         "room_depth_in", "slack_in", "verdict", "source_type", "source_ref", "fit_rule_source", "last_verified"],
        {}),
    ent("bunk-bed-clearance", "ReeWii Bunk Bed Clearance and Guardrail Dataset",
        "https://reewii.com/pages/bunk-bed-clearance",
        ["lower_mattress_in", "upper_mattress_in", "lower_foundation_in", "upper_foundation_in", "bunk_gap_in",
         "ceiling_height_in", "upper_mattress_top_in", "ceiling_gap_in", "guardrail_above_mattress_in",
         "frame_opening_in"],
        ["id", "scenario", "bunk_gap_in", "ceiling_gap_in", "guardrail_above_mattress_in", "frame_opening_in",
         "ladder", "verdict", "risk_class", "source_type", "source_ref", "last_verified"],
        {}),
    ent("outdoor-cover-size", "ReeWii Outdoor Furniture Cover Size Dataset",
        "https://reewii.com/pages/outdoor-cover-size",
        ["furniture_w_in", "furniture_d_in", "furniture_h_in", "cover_w_in", "cover_d_in", "cover_h_in",
         "slack_per_side_in", "drop_in"],
        ["id", "furniture_type", "furniture_w_in", "furniture_d_in", "furniture_h_in", "cover_w_in",
         "cover_d_in", "cover_h_in", "slack_per_side_in", "drop_in", "fit_band", "verdict", "source_type",
         "source_ref", "last_verified"],
        {}),
]

have = {x["key"] for x in d["datasets"]}
added = []
for n in NEW:
    if n["key"] in have:
        print("exists, skip", n["key"]); continue
    d["datasets"].append(n); added.append(n["key"])
d["_note"] = (d.get("_note") or "") + " Updated 2026-12-27: v2.5.0 adds three tables (sectional sofa depth, " \
    "bunk bed clearance, outdoor cover size), 25 -> 28 datasets."
io.open(P, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
print("added", added, "| total", len(d["datasets"]))
