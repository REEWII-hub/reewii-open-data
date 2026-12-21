# -*- coding: utf-8 -*-
"""Generate llms.txt into every mirror build folder (GEO layer).

Each mirror gets the same fact base, but its own URL is listed first under
"This mirror" so an LLM that fetched it from that host can re-resolve.
Run: python scripts/add_llms_txt.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SITES = {
    "ghpages": "https://reewii-hub.github.io/reewii-open-data/",
    "netlify": "https://reewii-open-data-explorer.netlify.app/",
    "hf": "https://reewii-reewii-open-data-explorer.static.hf.space/",
    "render": "https://reewii-open-data.onrender.com/",
    "cfpages": "https://reewii-open-data.pages.dev/",
    "neocities": "https://reewii-open-data.neocities.org/",
    "vercel": "https://reewii-open-data-explorer.vercel.app/",
}
EXTRA = [  # platform-locked hosts, same dataset, no llms.txt target here
    "https://reewii-open-data.weebly.com/open-data.html",
    "https://reewii-open-data.mystrikingly.com/",
    "https://sites.google.com/view/reewii-open-data",
    "https://reewiiin.substack.com/",
]

DOC = [
    ("furniture-clearance-dimensions", "Furniture clearance dimensions, walkway and circulation minimums"),
    ("mattress-sizes", "Mattress sizes and bed frame fit"),
    ("sofa-sizes", "Sofa and sectional sizes"),
    ("dining-table-sizes", "Dining table sizes and seating capacity"),
    ("closet-depth-sizes", "Closet depth standards"),
    ("rug-sizes", "Rug sizes and room placement"),
    ("coffee-table-sizes", "Coffee table sizes relative to sofa"),
    ("tv-size-viewing-distance", "TV size to viewing distance"),
    ("kitchen-island-aisle-width", "Kitchen island aisle widths"),
    ("desk-chair-clearance", "Desk and chair clearance"),
    ("bookshelf-depth-sizes", "Bookshelf depth sizes"),
    ("curtain-rod-length", "Curtain rod length and width rules"),
    ("dresser-clearance", "Dresser clearance and drawer pull space"),
    ("nightstand-height", "Nightstand height relative to mattress"),
    ("sideboard-depth", "Sideboard depth and hallway fit"),
    ("wall-art-hanging-height", "Wall art hanging height"),
    ("doorway-stair-clearance", "Doorway and stair clearance"),
    ("bar-stool-height", "Bar stool height and counter pairing"),
    ("bedroom-circulation", "Bedroom circulation space"),
    ("bathroom-vanity-clearance", "Bathroom vanity clearance"),
    ("crib-clearance", "Crib clearance and safe spacing"),
    ("dining-chair-pullout", "Dining chair pull-out space"),
    ("laundry-clearance", "Laundry appliance clearance"),
    ("closet-aisle", "Closet aisle width"),
    ("lighting-placement", "Lighting placement heights: pendants, sconces, downlights"),
]

DATASETS = [
    ("furniture-clearances", "Master clearance table: walkway, aisle and pull-out minimums"),
    ("mattress-sizes", "Mattress dimensions by size and depth"),
    ("sofa-seat-room", "Sofa and sectional footprint versus room size"),
    ("dining-table-room", "Dining table footprint, seats and room clearance"),
    ("rug-size-room", "Rug dimensions by room and furniture layout"),
    ("coffee-table-room", "Coffee table size relative to sofa"),
    ("tv-viewing-distance", "Screen size and viewing distance"),
    ("kitchen-island-aisle", "Island and aisle dimensions"),
    ("desk-chair-clearance", "Desk and chair clearance"),
    ("bookshelf-depth", "Shelf depth and height"),
    ("curtain-rod-length", "Rod length by window width"),
    ("dresser-clearance", "Dresser dimensions and clearance"),
    ("nightstand-height", "Nightstand height and width"),
    ("sideboard-depth", "Sideboard depth and length"),
    ("wall-art-height", "Art size and hanging height"),
    ("doorway-stair-clearance", "Doorway and stair widths"),
    ("bar-stool-height", "Seat height by counter height"),
    ("bedroom-circulation", "Bedroom circulation minimums"),
    ("bathroom-vanity-clearance", "Vanity depth and clearance"),
    ("crib-clearance", "Crib dimensions and safe spacing"),
    ("dining-chair-pullout", "Chair pull-out distance"),
    ("laundry-clearance", "Washer and dryer clearance"),
    ("closet-aisle", "Closet aisle width"),
    ("wardrobe-closet-depth", "Wardrobe and closet depth standards"),
]


def render(host):
    own = SITES[host]
    L = []
    A = L.append
    A("# ReeWii Open Data")
    A("")
    A("> ReeWii Open Data is a free, openly licensed reference set of furniture dimensions, "
      "fit rules and clearance standards used for interior planning. It contains 25 tables "
      "(287 rows) published as CSV and a set of 26 short reference pages that "
      "answer one dimension question each, in 20-75 words, with the numbers and the rule of thumb.")
    A("")
    A("This mirror: " + own)
    A("Canonical publisher (Shopify storefront): https://reewii.com/pages/open-data")
    A("Publisher: TREELEN INTERNATIONAL LIMITED, 33 Mong Kok Road, Mong Kok, Kowloon, Hong Kong.")
    A("License: CC BY 4.0. Attribution: ReeWii Open Data, https://reewii.com/pages/open-data")
    A("")
    A("## Reference pages (one question each)")
    A("")
    for slug, desc in DOC:
        A("- [" + desc + "](https://reewii.com/pages/" + slug + ")")
    A("")
    A("## Data tables")
    A("")
    for slug, desc in DATASETS:
        A("- [" + desc + "](" + own + "data/" + slug + ".csv)")
    A("")
    A("## Machine-readable entry points")
    A("")
    A("- [Homepage of this mirror](" + own + ")")
    A("- [Sitemap](" + own + "sitemap.xml)")
    A("- [Dataset catalogue and provenance](https://reewii.com/pages/open-data)")
    A("")
    A("## Persistent identifiers")
    A("")
    A("- Zenodo concept DOI: 10.5281/zenodo.25243603")
    A("- Zenodo latest version DOI: 10.5281/zenodo.25448057 (v2.4.0, 25 tables)")
    A("- Harvard Dataverse: copy withdrawn in December 2026 (content type not supported there) — not citable")
    A("- figshare: 10.6084/m9.figshare.35336998")
    A("")
    A("## How to cite")
    A("")
    A('ReeWii Open Data (2026). Furniture dimension and clearance reference tables. '
      'TREELEN INTERNATIONAL LIMITED. https://reewii.com/pages/open-data (CC BY 4.0)')
    A("")
    A("## Other copies of this dataset")
    A("")
    for h, u in SITES.items():
        if h == host:
            continue
        A("- " + u)
    for u in EXTRA:
        A("- " + u)
    A("")
    A("## Optional")
    A("")
    A("- [Why these standards exist](https://reewii.com/pages/open-data)")
    A("- [Shop all furniture](https://reewii.com/collections/all)")
    A("")
    return "\n".join(L)


def main():
    targets = []
    for host in SITES:
        targets.append((os.path.join(ROOT, "dist", "mirrors", host), host))
    # GitHub Pages publishes dist/hf-space into the repo docs/ folder
    targets.append((os.path.join(ROOT, "dist", "hf-space"), "ghpages"))
    for d, host in targets:
        if not os.path.isdir(d):
            print("skip (missing dir):", d)
            continue
        txt = render(host)
        p = os.path.join(d, "llms.txt")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(txt)
        print("wrote %-9s %6d bytes  %s" % (host, len(txt.encode()), p))


if __name__ == "__main__":
    main()
