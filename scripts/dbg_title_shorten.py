# -*- coding: utf-8 -*-
"""Debug the title shortening helper on real cases."""
import re

SUFFIX = " | ReeWii"
BUDGET = 60 - len(SUFFIX)
BRAND = re.compile(r"\s*[|\-\u2013\u2014]\s*(REEWII|ReeWii|Reewii|Ree Wii)\s*$", re.I)
STOP = {"&", "and", "with", "for", "or", "the", "a", "an", "in", "of", "to", "on", "at", "by", "-", ","}


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip(" ,-|–—")
    s = re.sub(r"[,\-&]\s*(&|and|or)$", "", s).strip(" ,-&")
    words = s.split()
    while words and words[-1].lower().strip('.,"') in STOP:
        words.pop()
    s = " ".join(words).strip(" ,-|&")
    s = s.strip('"').strip()
    return s


def shorten(core, verbose=False):
    core = tidy(BRAND.sub("", core))
    core = core.replace("é", "e").replace("É", "E").replace("’", "'")
    core = tidy(core)
    if len(core) <= BUDGET:
        return core
    parts = [p.strip() for p in re.split(r"\s+[-\u2013\u2014]\s+|\s*[,|]\s*", core) if p.strip()]
    if verbose:
        print("  core:", core, "| parts:", parts)
    built, seen = "", set()
    for p in parts:
        words = [w for w in re.findall(r"[A-Za-z][A-Za-z']+", p.lower()) if len(w) > 4]
        if any(w in seen for w in words):
            if verbose:
                print("    skip (dup):", p)
            continue
        trial = (built + " - " + p) if built else p
        if len(tidy(trial)) <= BUDGET:
            built = tidy(trial)
            seen.update(words)
            if verbose:
                print("    add:", p, "->", built)
        elif not built:
            cut = p[:BUDGET]
            if " " in cut:
                cut = cut.rsplit(" ", 1)[0]
            built = tidy(cut)
            seen.update(words)
            if verbose:
                print("    first-part trim:", p, "->", built)
        else:
            break
    if len(built) < 18 and parts:
        cut = parts[0][:BUDGET]
        if " " in cut:
            cut = cut.rsplit(" ", 1)[0]
        built = tidy(cut)
        if verbose:
            print("    fallback first part ->", built)
    return built or core[:BUDGET]


CASES = [
 "Vanity Stools - Modern Makeup Stools & Dressing Chairs | ReeWii",
 "Cabinets - Modern Storage Cabinets & Accent Credenzas | ReeWii",
 "Coat Racks, Freestanding Hall Trees & Rolling Garment Racks - REEWII",
 "Cabinets - Modern",
]
for c in CASES:
    print("IN :", c)
    out = shorten(c, verbose=True)
    print("OUT:", out, "+suffix =", len(out + SUFFIX), "chars\n")
