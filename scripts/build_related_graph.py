# -*- coding: utf-8 -*-
"""Build a per-collection related-link graph from real handle/count data, so every
collection page carries 5-8 relevant links instead of one boilerplate block.

Dry-run prints samples; --apply writes custom.rw_related metafields."""
import io, json, itertools, re, sys, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
APPLY = "--apply" in sys.argv
rows = json.load(io.open(ROOT + r"\reewii-open-data\dist\collections.json", encoding="utf-8"))

STYLE_KEYS = ["french-country", "shabby-chic", "mid-century-modern", "mid-century", "scandinavian",
              "contemporary", "traditional", "minimalist", "industrial", "farmhouse", "japandi",
              "modern", "rustic", "boho", "glam"]
ROOM_WORDS = {
    "bedroom": "bedroom", "beds": "bedroom", "bed": "bedroom", "nightstands": "bedroom",
    "dressers": "bedroom", "vanity": "bedroom", "mattresses": "bedroom",
    "living-room": "living", "sofa": "living", "sofas": "living", "coffee-table": "living",
    "end-tables": "living", "end-table": "living", "television-stands": "living",
    "bookcases": "living", "ottomans": "living", "accent-chairs": "living",
    "dining": "dining", "bar": "dining", "barstools": "dining", "buffets": "dining",
    "kitchen": "kitchen", "bathroom": "bathroom", "toilet": "bathroom",
    "office": "office", "desks": "office", "chair": "office",
    "outdoor": "outdoor", "patio": "outdoor", "garden": "outdoor",
    "entryway": "entryway", "hallway": "entryway", "shoe": "entryway",
    "storage": "storage", "cabinets": "storage", "cabinet": "storage",
    "lighting": "decor", "lamps": "decor", "wall-decor": "decor", "decor": "decor",
    "rugs": "decor", "mirrors": "decor", "pillows": "decor", "curtains": "decor",
    "pet": "other", "trash": "other", "saunas": "other", "planter": "outdoor",
    "planters": "outdoor", "benches": "living", "bench": "living", "chairs": "living",
}
STOP = set("and the for with of a an in on set of 2 1 3 4 5 6 7 8 9 0".split())
BROAD = {"furniture", "bedroom", "living-room", "dining-room", "office", "outdoor", "decor",
         "lighting", "seating", "storage", "clearance", "new-in", "on-sale-now", "all"}


def style_of(h):
    for k in STYLE_KEYS:
        if h == k or h.startswith(k + "-"):
            return k
    return ""


def tokens(h, style):
    base = h[len(style) + 1:] if style else h
    return {t for t in re.split(r"[-_]", base) if t and t not in STOP}


def room_of(h, style):
    base = h[len(style) + 1:] if style else h
    for word, room in ROOM_WORDS.items():
        if re.search(r"(^|-)" + re.escape(word) + r"($|-)", base):
            return room
    return ""


meta = {}
for h, n in rows.items():
    st = style_of(h)
    meta[h] = {"style": st, "tokens": tokens(h, st), "room": room_of(h, st), "n": n}

# room parents: the biggest plain (non-style) collection of each room
parents = {}
for room in set(m["room"] for m in meta.values() if m["room"]):
    cands = [(meta[h]["n"], h) for h, m in meta.items()
             if m["room"] == room and not m["style"] and m["n"] > 0]
    if cands:
        parents[room] = max(cands)[1]
print("room parents:", json.dumps(parents, ensure_ascii=False))

FALL = ["fall-decor", "fall-decor-under-20", "fall-decor-20-50", "fall-living-room",
        "fall-front-door", "fall-flameless-candles", "fall-throw-pillow-covers", "fall-wreaths",
        "fall-dried-plants", "dried-flowers"]
HOLIDAY = ["holiday", "holiday-gifts", "christmas", "new-year-2027", "seasonal-and-holiday-d-cor"]


VARIANTS = {"mdf", "white", "brown", "black", "grey", "gray", "oak", "round", "rectangular",
            "square", "set", "sets", "queen", "king", "twin", "full", "1", "2", "3", "4", "5",
            "6", "and", "with", "for", "the", "in", "of", "piece", "pcs", "inch", "inchs",
            "dressers", "dresser", "table", "tables", "chair", "chairs", "sofa", "sofas",
            "cabinet", "cabinets", "bench", "benches", "lamp", "lamps", "side", "end"}


def near_dup(a, b):
    """True when b is just a material/colour/size variant of a."""
    ta, tb = meta[a]["tokens"], meta[b]["tokens"]
    if ta == tb:
        return True
    big, small = (ta, tb) if len(ta) >= len(tb) else (tb, ta)
    return small <= big and (big - small) <= VARIANTS and len(big - small) <= 2


def related(h):
    m = meta[h]
    fam = []
    if "fall" in h or "autumn" in h:
        fam = [c for c in FALL if meta.get(c, {}).get("n", 0) > 0]
    elif any(k in h for k in ("holiday", "christmas", "new-year")):
        fam = [c for c in HOLIDAY if meta.get(c, {}).get("n", 0) > 0]
    fam = [c for c in fam if c != h]

    if m["n"] == 0:
        # empty collection: still give crawlers a way out
        out = [c for c in fam[:3]]
        par = parents.get(m["room"])
        if par and par != h:
            out.append(par)
        for c in sorted(meta, key=lambda x: -meta[x]["n"]):
            if len(out) >= 4:
                break
            if c == h or meta[c]["n"] == 0 or c in out:
                continue
            if m["style"] and meta[c]["style"] != m["style"]:
                continue
            if m["room"] and meta[c]["room"] != m["room"]:
                continue
            out.append(c)
        return out[:6]

    is_hub = bool(m["style"]) and h == m["style"] + "-home-furniture"
    scored = []
    for b, mb in meta.items():
        if b == h or mb["n"] == 0:
            continue
        if b.startswith(h + "-") and ((mb["tokens"] - m["tokens"]) <= VARIANTS):
            continue        # this is just a material/size variant of the page itself
        s = 0.0
        if m["room"] and m["room"] == mb["room"]:
            s += 3
        if h.startswith(b + "-") or b.startswith(h + "-"):
            s += 4
        s += 3 * min(2, len(m["tokens"] & mb["tokens"]))
        if m["style"] and m["style"] == mb["style"]:
            s += 3
        elif bool(m["style"]) != bool(mb["style"]):
            s -= 4
        # topical = shares a real thread; room-only = same room, weaker filler
        topical = bool(m["tokens"] & mb["tokens"]) or b == parents.get(m["room"]) \
            or b in fam or (m["style"] and m["style"] == mb["style"])
        if not topical and not (m["room"] and m["room"] == mb["room"]):
            continue
        if b in fam:
            s += 8
        if b in BROAD:
            s -= 2
        if b == parents.get(m["room"]):
            s += 4
        if (mb["tokens"] - m["tokens"]) & VARIANTS:
            s -= 6          # material / colour / size variant of the same thing
        if s <= 0:
            continue
        s += min(1.0, mb["n"] / 2000.0)
        scored.append((s, mb["n"], b, topical))
    scored.sort(reverse=True)
    topical_list = [(s, n, b) for s, n, b, t in scored if t]
    roomonly_list = [(s, n, b) for s, n, b, t in scored if not t]

    picked = []
    fam_use = {}

    def head_family(b):
        for t in sorted(meta[b]["tokens"]):
            if t not in ROOM_WORDS and t not in VARIANTS and len(t) > 2:
                return t[:3]
        return b[:3]

    for c in fam[:4]:
        if c not in picked:
            picked.append(c)
            fam_use[head_family(c)] = fam_use.get(head_family(c), 0) + 1
    for _, _, b in topical_list:
        if len(picked) >= 8:
            break
        if b in picked:
            continue
        if any(near_dup(b, p) for p in picked):
            continue
        fk = head_family(b)
        if fam_use.get(fk, 0) >= 2:
            continue
        # keep the block varied: at most two picks sharing 2+ category tokens
        shared_deep = sum(1 for p in picked
                          if len((meta[b]["tokens"] & meta[p]["tokens"]) - {m["room"]}) >= 2)
        if shared_deep >= 2:
            continue
        picked.append(b)
        fam_use[fk] = fam_use.get(fk, 0) + 1

    # same-room filler, only until the block is usable
    if len(picked) < 5:
        for _, _, b in roomonly_list:
            if len(picked) >= 5:
                break
            if b in picked or any(near_dup(b, p) for p in picked):
                continue
            picked.append(b)
    if is_hub:
        own = [b for b in picked if meta[b]["style"] == m["style"]]
        other = [b for b in picked if meta[b]["style"] != m["style"]]
        picked = (own + other)[:8]
    par = parents.get(m["room"])
    if not fam and par and par != h and par not in picked:
        picked = ([par] + picked)[:8]
    return picked[:8]


graph = {h: related(h) for h in meta}
lens = collections.Counter(len(v) for v in graph.values())
print("link-count distribution:", dict(sorted(lens.items())))
print("zero-link collections:", sum(1 for v in graph.values() if not v))

for h in ["nightstands", "boho-nightstands", "glam-buffets-sideboards", "coffee-tables",
          "fall-decor", "christmas", "bedroom-dressers-and-nightstands", "kitchen-knives",
          "japandi-home-furniture"]:
    if h in graph:
        print("%-36s -> %s" % (h, ", ".join(graph[h])))

io.open(ROOT + r"\reewii-open-data\dist\related-graph.json", "w", encoding="utf-8").write(
    json.dumps(graph, ensure_ascii=False, indent=1))
print("saved dist\\related-graph.json")

if APPLY:
    import http.client, ssl
    env = {}
    for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
        if "=" in l:
            k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
    SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
    API = env["SHOPIFY_API_VERSION"]
    CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
    import rwsock; C = rwsock.connect(SHOP, CTX)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

    def gql(q, v):
        C.request("POST", "/admin/api/%s/graphql.json" % API,
                  body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
        return json.loads(C.getresponse().read().decode()).get("data") or {}

    # map handle -> id
    Q = """query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
      nodes{ id handle } } }"""
    ids, cur = {}, None
    while True:
        d = gql(Q, {"c": cur})["collections"]
        for n in d["nodes"]:
            ids[n["handle"]] = n["id"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]

    M = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){
      userErrors{ field message } } }"""
    items = [{"ownerId": ids[h], "namespace": "custom", "key": "rw_related",
              "type": "single_line_text_field", "value": ",".join(v)}
             for h, v in graph.items() if v and h in ids]
    print("metafields to write:", len(items))
    bad = 0
    for i in range(0, len(items), 25):
        d = gql(M, {"m": items[i:i + 25]})
        err = (d.get("metafieldsSet") or {}).get("userErrors") or []
        if err:
            bad += len(err)
            print("  batch", i // 25, json.dumps(err)[:200])
    print("write errors:", bad)
