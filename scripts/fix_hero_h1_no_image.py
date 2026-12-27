# -*- utf-8 -*-
"""Let the collection hero render its H1 even when no hero image metafield exists."""
import io

P = "theme_snapshot/pdp/snippets__rw-collection-hero.liquid"
t = io.open(P, encoding="utf-8").read()

OLD_OPEN = "  {%- if rw_i1 != blank or rw_i2 != blank -%}\n"
NEW_OPEN = "  {%- if collection.title != blank or rw_i1 != blank or rw_i2 != blank -%}\n"
assert OLD_OPEN in t, "open guard not found"
t = t.replace(OLD_OPEN, NEW_OPEN, 1)

OLD_MEDIA = '      <div class="rw-chero__media">'
NEW_MEDIA = '      {%- if rw_i1 != blank or rw_i2 != blank -%}\n      <div class="rw-chero__media">'
assert OLD_MEDIA in t
t = t.replace(OLD_MEDIA, NEW_MEDIA, 1)

OLD_MEDIA_END = "      </div>\n    </div>\n  </section>"
NEW_MEDIA_END = "      </div>\n      {%- endif -%}\n    </div>\n  </section>"
assert OLD_MEDIA_END in t
t = t.replace(OLD_MEDIA_END, NEW_MEDIA_END, 1)

# text-only variant: single column when there is no media
OLD_IN = ".rw-chero__in{max-width:1900px;margin:0 auto;padding:0 clamp(16px,4vw,88px);display:grid;grid-template-columns:0.86fr 1.85fr;gap:clamp(16px,2.4vw,40px);align-items:center}"
NEW_IN = OLD_IN + "\n    .rw-chero--text .rw-chero__in{grid-template-columns:minmax(0,1fr);max-width:1100px}\n    .rw-chero--text .rw-chero__text{max-width:70ch}"
assert OLD_IN in t
t = t.replace(OLD_IN, NEW_IN, 1)

OLD_SEC = '<section class="rw-chero" aria-label="{{ collection.title | escape }}">'
NEW_SEC = '<section class="rw-chero{% if rw_i1 == blank and rw_i2 == blank %} rw-chero--text{% endif %}" aria-label="{{ collection.title | escape }}">'
assert OLD_SEC in t
t = t.replace(OLD_SEC, NEW_SEC, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("chars:", len(t))
