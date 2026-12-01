#!/usr/bin/env python3
"""Fetch the public input files for CarbonBudgetsCompared into ./input/.

Downloads what can be retrieved without authentication, verifies what is already
present, and reports anything that has to be fetched by hand together with the
page to get it from. Several of the inputs sit behind registration or terms
acceptance and cannot be automated; those are listed rather than guessed at.

Usage
-----
    python fetch_inputs.py              # fetch what is missing
    python fetch_inputs.py --list       # show the registry and status, fetch nothing
    python fetch_inputs.py --force      # re-download even if present
    python fetch_inputs.py --only gistemp hadcrut

Downloads are written to a .part file and renamed on success, so an interrupted
run never leaves a truncated file that looks complete.
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

INPUT_DIR = Path(__file__).parent / "input"
TIMEOUT = 60
CHUNK = 1 << 20


@dataclass
class Item:
    key: str
    filename: str
    note: str
    url: str | None = None          # direct download
    zenodo: tuple[int, str] | None = None   # (record id, filename within record)
    landing: str = ""               # where a human should go
    manual_reason: str = ""         # why it cannot be automated
    aliases: list[str] = field(default_factory=list)  # other names seen in the wild


REGISTRY: list[Item] = [
    Item(
        key="gistemp",
        filename="temperature_data.csv",
        note="NASA GISTEMP v4 global annual anomaly (J-D column).",
        url="https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv",
        landing="https://data.giss.nasa.gov/gistemp/",
    ),
    Item(
        key="hadcrut",
        filename="HadCRUT.5.0.2.0.analysis.summary_series.global.annual.csv",
        note="HadCRUT5 global annual summary series.",
        url=(
            "https://www.metoffice.gov.uk/hadobs/hadcrut5/data/current/analysis/"
            "diagnostics/HadCRUT.5.0.2.0.analysis.summary_series.global.annual.csv"
        ),
        landing="https://www.metoffice.gov.uk/hadobs/hadcrut5/",
    ),
    Item(
        key="infiller",
        filename="ar6_emissions_vetted_infillerdatabase.csv",
        note="AR6 vetted infiller database.",
        zenodo=(6390768, "*infillerdatabase*.csv"),
        landing="https://doi.org/10.5281/zenodo.6390768",
        aliases=[
            "1652361598937-ar6_emissions_vetted_infillerdatabase_"
            "10.5281-zenodo.6390768 (1).csv"
        ],
    ),
    Item(
        key="ar6db",
        filename="AR6_Scenarios_Database_World_v1.1.csv",
        note="AR6 Scenarios Database, World region. Large, around 1 GB.",
        landing="https://data.ece.iiasa.ac.at/ar6/",
        manual_reason="requires an account and acceptance of the database terms",
    ),
    Item(
        key="ar6meta",
        filename="AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx",
        note="AR6 Scenarios Database metadata, sheet meta_Ch3vetted_withclimate.",
        landing="https://data.ece.iiasa.ac.at/ar6/",
        manual_reason="requires an account and acceptance of the database terms",
    ),
    Item(
        key="gcb2025",
        filename="Global_Carbon_Budget_2025.xlsx",
        note="Global Carbon Budget 2025, sheet 'Global Carbon Budget', header row 22.",
        landing="https://globalcarbonbudget.org/carbonbudget/",
        manual_reason="release URL changes each year",
        aliases=["Global_Carbon_Budget_2025_v0.7_plus_paper.xlsx",
                 "Global_Carbon_Budget_2025_v0.3.xlsx"],
    ),
    Item(
        key="gcb2023nfce",
        filename="GCB2023_NFCE_plotdata.csv",
        note="Global Carbon Budget 2023 national fossil emissions, World row.",
        landing="https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023",
        manual_reason="served from a dated supplement bundle",
    ),
    Item(
        key="oscar_luc",
        filename="National_LandUseChange_Carbon_Emissions_2023v1.0.xlsx",
        note="OSCAR land-use change emissions, sheet 'OSCAR'. Used before 1959.",
        landing="https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023",
        manual_reason="served from a dated supplement bundle",
        aliases=["National_LandUseChange_Carbon_Emissions_2023v1.0 (1).xlsx"],
    ),
    Item(
        key="ipcc_fig211a",
        filename="Temperature_IPCC_Figure2_11_panel_a.csv",
        note="IPCC AR6 WGI Figure 2.11a, four-dataset mean, 1850-2020.",
        landing="https://catalogue.ceda.ac.uk/",
        manual_reason="figure data are distributed per-figure through CEDA",
    ),
]
# AERA-MIP_warming_cumemissions_20202050.csv is a derived extract and is committed to
# ./input/ directly, so it is not listed here.


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "CarbonBudgetsCompared"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read()


def _download(url: str, dest: Path, expect_md5: str | None = None) -> None:
    """Stream to a .part file, checksum if we have one, then rename."""
    part = dest.with_suffix(dest.suffix + ".part")
    digest = hashlib.md5()
    req = urllib.request.Request(url, headers={"User-Agent": "CarbonBudgetsCompared"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r, open(part, "wb") as out:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while chunk := r.read(CHUNK):
            out.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            if total:
                pct = 100 * done / total
                print(f"\r    {done/1e6:,.1f} / {total/1e6:,.1f} MB ({pct:4.1f}%)",
                      end="", flush=True)
        if total:
            print()
    if expect_md5 and digest.hexdigest() != expect_md5:
        part.unlink(missing_ok=True)
        raise ValueError(f"checksum mismatch: expected {expect_md5}, "
                         f"got {digest.hexdigest()}")
    part.replace(dest)


def _zenodo_file(record: int, pattern: str) -> tuple[str, str | None]:
    """Resolve (download url, md5) for the first file in a record matching pattern."""
    import fnmatch
    import json

    meta = json.loads(_get(f"https://zenodo.org/api/records/{record}"))
    for entry in meta.get("files", []):
        name = entry.get("key", "")
        if fnmatch.fnmatch(name, pattern):
            url = entry["links"]["self"]
            checksum = entry.get("checksum", "")
            md5 = checksum.split(":", 1)[1] if checksum.startswith("md5:") else None
            return url, md5
    names = [e.get("key") for e in meta.get("files", [])]
    raise LookupError(f"no file matching {pattern!r} in Zenodo record {record}. "
                      f"Found: {names}")


def _present(item: Item) -> Path | None:
    """Return the path of this input if it is already there, under any known name."""
    for name in [item.filename, *item.aliases]:
        p = INPUT_DIR / name
        if p.exists() and p.stat().st_size > 0:
            return p
    return None


def status(item: Item) -> str:
    """Status without touching the network."""
    existing = _present(item)
    if existing:
        if existing.name != item.filename:
            return f"present as {existing.name!r}; rename to {item.filename!r}"
        return "present"
    return "manual" if item.manual_reason else "fetchable"


def fetch(item: Item, force: bool) -> str:
    current = status(item)
    if not force and current.startswith("present"):
        return current

    dest = INPUT_DIR / item.filename
    try:
        if item.url:
            print(f"  downloading {item.filename}")
            _download(item.url, dest)
            return "downloaded"
        if item.zenodo:
            record, pattern = item.zenodo
            print(f"  resolving Zenodo record {record}")
            url, md5 = _zenodo_file(record, pattern)
            print(f"  downloading {item.filename}")
            _download(url, dest, md5)
            return "downloaded"
    except (urllib.error.URLError, OSError, ValueError, LookupError) as exc:
        return f"FAILED: {type(exc).__name__}: {exc}"

    return "manual"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="show status, fetch nothing")
    ap.add_argument("--force", action="store_true", help="re-download even if present")
    ap.add_argument("--only", nargs="+", metavar="KEY", help="restrict to these keys")
    args = ap.parse_args()

    INPUT_DIR.mkdir(exist_ok=True)
    items = REGISTRY
    if args.only:
        unknown = set(args.only) - {i.key for i in REGISTRY}
        if unknown:
            print(f"unknown key(s): {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        items = [i for i in REGISTRY if i.key in args.only]

    results: list[tuple[Item, str]] = []
    for item in items:
        if args.list:
            results.append((item, status(item)))
            continue
        print(f"[{item.key}]")
        results.append((item, fetch(item, args.force)))

    width = max(len(i.key) for i, _ in results)
    print("\n" + "=" * 72)
    for item, state in results:
        print(f"  {item.key:<{width}}  {state}")

    manual = [i for i, s in results if s == "manual"]
    pending = [i for i, s in results if s == "fetchable"]
    failed = [(i, s) for i, s in results if s.startswith("FAILED")]
    renames = [(i, s) for i, s in results if s.startswith("present as")]

    if renames:
        print("\nFiles present under a download-mangled name. Rename them, or update")
        print("the notebook paths to match:")
        for item, state in renames:
            print(f"  {state.split('present as ')[1].split(';')[0]} -> {item.filename!r}")

    if failed:
        print("\nFailed. Check the landing page, the URL may have moved:")
        for item, state in failed:
            print(f"  {item.filename}\n    {state}\n    {item.landing}")

    if pending:
        print("\nThese can be fetched automatically. Run without --list:")
        for item in pending:
            print(f"  {item.filename}")

    if manual:
        print("\nFetch these by hand into ./input/ :")
        for item in manual:
            print(f"\n  {item.filename}")
            print(f"    {item.note}")
            print(f"    not automated: {item.manual_reason}")
            print(f"    {item.landing}")

    missing_after = [i for i, s in results if not s.startswith(("present", "downloaded"))]
    if missing_after:
        print(f"\n{len(missing_after)} of {len(results)} inputs still needed.")
        return 1
    print("\nAll inputs present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
