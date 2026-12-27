# -*- coding: utf-8 -*-
"""Put DOI / version / Cite as near the top of the Hugging Face dataset card, then push."""
import io, os, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
LIVE = os.path.join(ROOT, "dist", "hf_card_live.md")
CARD = os.path.join(ROOT, "hf", "reewii-open-data", "README.md")
REPO = "reewii/reewii-open-data"

TOP = """**DOI — cite this: [10.5281/zenodo.25243603](https://doi.org/10.5281/zenodo.25243603)** · data v2.2.0 (catalogue release v2.3.0) · 24 tables, 275 rows · CC BY 4.0 · last verified 2026-12-16

> **Cite as:** ReeWii. (2026). *ReeWii Open Data: 24 US furniture sizing and clearance datasets* (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
>
> That concept DOI always resolves to the newest release. Version-specific DOI for this data: 10.5281/zenodo.25290889. Do not cite 10.5281/zenodo.25243604 (16 tables, v2.0.0) — superseded snapshot. BibTeX, APA, MLA, Chicago: <https://reewii.com/pages/cite-reewii-open-data>

"""

LIC_OLD = """Data files are CC BY 4.0. Attribute "ReeWii Open Data, reewii.com". Cite the version you used: ids are stable, links and verification dates move. `CITATION.cff` in the source repository is authoritative."""

LIC_NEW = """Data files are CC BY 4.0. Row ids are stable; what moves is the verification date.

Cite with the concept DOI, which always resolves to the newest release:

```
ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0)
[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
```

Version-specific DOI for this data (v2.2.0): `10.5281/zenodo.25290889`. Do not cite `10.5281/zenodo.25243604` (16 tables, v2.0.0) or figshare `10.6084/m9.figshare.35336998` — both are superseded snapshots of an earlier, smaller set. `CITATION.cff` in the source repository is authoritative, and BibTeX / APA / MLA / Chicago are on <https://reewii.com/pages/cite-reewii-open-data>."""


def build():
    s = io.open(LIVE, encoding="utf-8").read()
    anchor = "instead of copied.\n\n## Tables"
    if "Cite as:** ReeWii." in s:
        print("SKIP: card already carries the cite block")
        return None
    if anchor not in s:
        raise SystemExit("anchor not found")
    s = s.replace(anchor, "instead of copied.\n\n" + TOP + "## Tables", 1)
    if LIC_OLD in s:
        s = s.replace(LIC_OLD, LIC_NEW, 1)
    else:
        print("WARN: licence paragraph not matched")
    io.open(CARD, "w", encoding="utf-8", newline="\n").write(s)
    print("card chars:", len(s))
    return s


def push():
    from huggingface_hub import HfApi
    tok = io.open(os.path.join(ROOT, ".hf_token"), encoding="utf-8-sig").read().strip()
    api = HfApi(token=tok)
    who = api.whoami()
    print("HF user:", who.get("name"))
    out = api.upload_file(path_or_fileobj=CARD, path_in_repo="README.md",
                          repo_id=REPO, repo_type="dataset",
                          commit_message="docs: DOI, catalogue version and Cite as at the top of the card")
    print("commit:", out.commit_url if hasattr(out, "commit_url") else out)


if __name__ == "__main__":
    if build() is None:
        sys.exit(0)
    if "--apply" in sys.argv:
        push()
