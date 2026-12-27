# -*- utf-8 -*-
"""把 14 个风格页 FAQ 从 4 问补到 5 问（对齐「FAQ 5–7 条」内容规范），并写回元字段。"""
import io, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "style_faq.json")
BAK = os.path.join(ROOT, "data", "style_faq_4q_backup.json")

Q5 = {
 "boho": {
  "q": "How do I keep a boho room from looking messy?",
  "a": "Anchor the room with two things that never move: one large rug and one closed storage piece. Then cap the layering &mdash; three textile patterns in a room, not eight &mdash; and keep plants to one height band so they read as a group. Boho looks collected when the floor is clear and the surfaces are mostly empty; it looks messy when every surface is a display. Check the <a href=\"/pages/rug-sizes\">rug size chart</a> first so the rug is big enough to hold the seating group together."},
 "glam": {
  "q": "Does glam work in a small apartment, or does it need a big room?",
  "a": "It works small if you spend the shine on one piece and bounce light with a mirror. In a studio or a 400 sq ft living room, choose a mirrored console or a single velvet chair, keep the rest matte and light-toned, and mount lighting on the wall instead of hanging a chandelier. Metallic finishes should all be the same &mdash; mixing brass and chrome is what makes small glam rooms look cheap."},
 "rustic": {
  "q": "How do I keep a rustic room from feeling like a cabin?",
  "a": "Limit yourself to two wood tones across the whole room, keep the walls light, and add textiles that are smooth rather than nubby &mdash; linen, cotton, flat-weave wool. One heavy live-edge piece is enough; a second heavy piece turns the room into a lodge. Metal hardware in one finish (iron or black) ties the wood together without adding another texture."},
 "modern": {
  "q": "How do I light a modern room without it feeling like an office?",
  "a": "Layer three sources and keep them warm: 2700K for living areas, a floor or table lamp at seated height (40&ndash;46 in to the bottom of the shade), and one sculptural fixture as the statement. Avoid recessed downlights as the only source &mdash; a grid of them is what reads as office. Heights and spacing are in the <a href=\"/pages/lighting-placement\">lighting placement guide</a>."},
 "japandi": {
  "q": "How many wood tones should a Japandi room use?",
  "a": "Two, and they should be close in value: pale oak with walnut, or ash with smoked oak. Three or more tones is what breaks the calm. Avoid orange-toned stains such as cherry and honey pine &mdash; Japandi wood is matte, low-sheen and slightly grey. If you already own a warm-toned piece, put it on the side wall rather than in the centre of the room."},
 "traditional": {
  "q": "Do I need a matching suite to get a traditional room right?",
  "a": "No &mdash; and matching suites are the fastest way to make traditional look dated. What traditional actually requires is symmetry and consistency: paired lamps, paired chairs, one metal finish, and a rug that reaches under the front legs of every seat. Choose pieces that share a wood stain or an upholstery texture rather than a catalogue number. Check <a href=\"/pages/rug-sizes\">rug sizing</a> before you commit to a pattern."},
 "industrial": {
  "q": "What lighting suits an industrial room?",
  "a": "Warm bulbs in visible fixtures: cage pendants, a machinist-style task lamp, or an enamel shade over a dining table, all at 2700K. Keep the count low &mdash; two or three fixtures in a living room, not a row of six. Exposed bulbs should be frosted or shaded so the room is not glare. Pendant heights over a table are in the <a href=\"/pages/lighting-placement\">lighting guide</a>."},
 "minimalist": {
  "q": "Where do I put everything in a minimalist room without visible clutter?",
  "a": "Closed storage in one material and one colour, sized to the wall so it reads as architecture rather than furniture, and one basket or tray convention for everything that has no home. The rule that keeps minimalism liveable is that every object has a designated place within two steps of where it is used. Depth and clearance numbers for storage are in the <a href=\"/pages/bookshelf-depth-sizes\">bookshelf depth guide</a>."},
 "farmhouse": {
  "q": "How do I keep farmhouse from looking like a catalogue set?",
  "a": "Drop the signage and the fake antiques. Farmhouse reads real when the wear is real: an unpainted wood top, a chair that has been used, linen that has been washed. Mix one painted piece with one raw wood piece, keep the palette to white, cream, sage and black, and let the kitchen hardware and lighting carry the period detail instead of decorative props."},
 "contemporary": {
  "q": "How do I use curved pieces without the room looking dated in two years?",
  "a": "One curve per zone, and let it be the piece you sit on or eat at rather than a decorative object. Curves date fastest when they are small and everywhere &mdash; scalloped mirrors, wavy consoles, boucl&eacute; everything. A curved sofa or a round table stays current because the shape solves a real problem: it removes a corner from the walkway. Check the walkway with the <a href=\"/pages/furniture-clearance-dimensions\">clearance chart</a> before choosing."},
 "scandinavian": {
  "q": "How much white is too much white in a Scandinavian room?",
  "a": "White walls are fine; a white room is not. Keep walls and ceiling light, then add at least two wood tones, one soft colour (sage, dusty blue or clay), and one texture that is not smooth &mdash; wool, boucl&eacute;, sheepskin. Scandinavian rooms that feel cold are usually missing the wood layer, not the colour layer."},
 "french-country": {
  "q": "How do I get French country without heavy carved furniture?",
  "a": "Choose painted finishes over carving, lighter woods over dark stains, and linen or cotton over velvet. The look survives on proportion and patina: a slightly tapered leg, a rounded chair back, a bleached oak top. Keep the palette to cream, grey-green, faded blue and natural linen, and let one antique or vintage piece be the only aged element."},
 "shabby-chic": {
  "q": "How do I stop shabby chic from just looking damaged?",
  "a": "Distress should be deliberate and structural things should be sound: check joints, drawer runners and leg bottoms before you paint anything. Rub wear on edges and high-touch spots only, seal with a matte finish so it does not keep chipping, and keep upholstery clean and plump &mdash; a sagging seat reads as broken, not romantic. Slipcovers in washed linen are the low-risk route."},
 "mid-century-modern": {
  "q": "Which wood tone defines mid-century, and can I mix walnut and teak?",
  "a": "Walnut, teak and oiled oak are the three core tones, and walnut-plus-teak is the classic pairing as long as the two sit in the same value range. Avoid cherry, mahogany and orange-stained pine &mdash; they pull the room toward traditional. Keep metal to brass or black, and repeat the primary wood once in a small piece such as a lamp base or a side table."},
}


def main():
    d = json.load(io.open(DATA, encoding="utf-8"))
    if not os.path.exists(BAK):
        json.dump(d, io.open(BAK, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("backup ->", BAK)
    changed = 0
    for k, qa in Q5.items():
        if k not in d:
            print("缺少风格:", k)
            continue
        if any(x["q"] == qa["q"] for x in d[k]["faq"]):
            print("  %-20s 已有该问，跳过" % k)
            continue
        d[k]["faq"].append(qa)
        changed += 1
        print("  %-20s 4 -> %d" % (k, len(d[k]["faq"])))
    json.dump(d, io.open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("updated styles:", changed, "| total styles:", len(d),
          "| all >=5:", all(len(v["faq"]) >= 5 for v in d.values()))


if __name__ == "__main__":
    main()
