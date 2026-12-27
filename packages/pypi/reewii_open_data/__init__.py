"""ReeWii Open Data - US furniture dimension and clearance datasets.

28 tables, 331 rows, inches. Both the closed size and the clearance each
piece needs in use.

Usage:

    import reewii_open_data as rod

    rod.list_tables()                  # 28 names
    rod.table("sofa-seat-room")        # list of dicts
    rod.load("sofa-seat-room", seats=3)
    rod.columns("rug-size-room")
    rod.meta()                         # version, license, DOI

Data: CC BY 4.0. Version DOI 10.5281/zenodo.25672388 (v2.5.0);
concept DOI 10.5281/zenodo.25243603 always resolves to the latest version.
"""

from __future__ import annotations

import csv
import os
from typing import Any, Callable, Dict, List, Optional, Union

__version__ = "2.4.0"
__all__ = [
    "list_tables",
    "table",
    "load",
    "columns",
    "meta",
    "VERSION",
    "LICENSE",
    "DOI",
    "CONCEPT_DOI",
    "HOME_URL",
]

VERSION = __version__
LICENSE = "CC-BY-4.0"
DOI = "10.5281/zenodo.25672388"
CONCEPT_DOI = "10.5281/zenodo.25243603"
HOME_URL = "https://reewii.com/pages/open-data"

_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _csv_path(name: str) -> str:
    safe = str(name).lower().removesuffix(".csv")
    if not safe.replace("-", "").replace("_", "").isalnum():
        raise ValueError("Invalid dataset name: %r" % (name,))
    path = os.path.join(_DATA_DIR, safe + ".csv")
    if not os.path.isfile(path):
        raise KeyError(
            "Unknown dataset %r. Available: %s" % (name, ", ".join(list_tables()))
        )
    return path


def _coerce(raw: str) -> Any:
    if raw == "":
        return None
    try:
        if "." in raw:
            return float(raw)
        return int(raw)
    except ValueError:
        return raw


def list_tables() -> List[str]:
    """All dataset names in this package, sorted."""
    if not os.path.isdir(_DATA_DIR):
        return []
    return sorted(
        f[:-4] for f in os.listdir(_DATA_DIR) if f.lower().endswith(".csv")
    )


def table(name: str) -> List[Dict[str, Any]]:
    """Rows of one table as a list of dicts, numeric cells coerced."""
    path = _csv_path(name)
    out: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            out.append({k: _coerce((v or "").strip()) for k, v in row.items() if k})
    return out


def columns(name: str) -> List[str]:
    """Column names of one table."""
    path = _csv_path(name)
    with open(path, "r", encoding="utf-8-sig", newline="") as fh:
        return next(csv.reader(fh), [])


def load(
    name: str,
    where: Optional[Union[Callable[[Dict[str, Any]], bool], Dict[str, Any]]] = None,
    **filters: Any
) -> List[Dict[str, Any]]:
    """Filtered rows.

    rod.load("sofa-seat-room", seats=3)
    rod.load("sofa-seat-room", where=lambda r: (r.get("width_in") or 0) >= 80)
    """
    rows = table(name)
    if callable(where):
        rows = [r for r in rows if where(r)]
    elif isinstance(where, dict):
        filters = {**where, **filters}
    if filters:
        rows = [
            r for r in rows if all(r.get(k) == v for k, v in filters.items())
        ]
    return rows


def meta() -> Dict[str, Any]:
    """Package level metadata."""
    return {
        "name": "reewii-open-data",
        "version": __version__,
        "license": LICENSE,
        "doi": DOI,
        "concept_doi": CONCEPT_DOI,
        "home": HOME_URL,
        "tables": len(list_tables()),
        "rows": sum(len(table(t)) for t in list_tables()),
    }
