# -*- coding: utf-8 -*-
"""Replicate the candidate-extend loop for string-lights to see why it did not break."""
import io, json, re

BUDGET, SUFFIX = 49, " | ReeWii"
BRAND = re.compile(r"\s*[|\-–—]\s*reewii\s*$", re.I)
STOP = {"&", "and", "with", "for", "or", "the", "a", "an", "in", "of", "to", "on", "at", "by", "-",
        ",", "rolling", "folding", "foldable", "heavy", "duty", "large", "small", "modern",
        "classic", "luxury", "premium", "portable", "adjustable", "stackable", "multi",
        "electric", "waterproof", "privacy", "patio", "all-weather", "multifunctional",
        "dressing", "bistro", "accent", "wall", "home", "bedroom", "holiday",
        "vintage", "indoor", "executive", "ceramic", "cooling", "plush", "toddler", "travel",
        "tabletop", "decorative", "unique", "lifelike", "ultralight", "compressible", "solar",
        "smart", "reversible", "sectional", "outdoor"}


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip(" ,-|–—:")
    s = re.sub(r"[,\-&]\s*(&|and|or)$", "", s).strip(" ,-&")
    words = s.split()
    while words and words[-1].lower().strip('.,":') in STOP:
        words.pop()
    s = " ".join(words).strip(" ,-|&:")
    s = s.strip('"').strip(" :")
    return s


old = "String Lights - Outdoor Patio, Bistro & Fairy Lights - ReeWii"
norm = tidy(BRAND.sub("", old)).replace("é", "e").replace("É", "E").replace("’", "'")
norm = tidy(re.sub(r"\b360\s*°\s*", "", norm))
core = "String Lights"
words, base_n = norm.split(), len(core.split())
print("norm:", norm)
print("words:", words, "base_n:", base_n)
for extra in range(1, 6):
    cand = tidy(" ".join(words[:base_n + extra]))
    print("  extra=%d cand=%r len=%d" % (extra, cand, len(cand)))
