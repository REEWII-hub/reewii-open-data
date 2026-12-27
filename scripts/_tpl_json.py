# -*- coding: utf-8 -*-
"""Parse Shopify template JSON that starts with a /* ... */ comment block."""
import io, json, re, sys


def load(path):
    raw = io.open(path, encoding="utf-8-sig").read()
    raw = re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S).strip()
    return json.loads(raw)


if __name__ == "__main__":
    d = load(sys.argv[1])
    for sk, sv in d["sections"].items():
        print(sk, "|", sv.get("type"))
    print("ORDER:", d["order"][:10])
