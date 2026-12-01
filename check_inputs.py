#!/usr/bin/env python3
"""Check that the input files for CarbonBudgetsCompared are present and correctly named.

Every input either sits behind registration or is served from a dated bundle, so none
can be downloaded without a browser. This script therefore does not fetch anything. It
reports what is present, what is missing and where to get it, and it recognises the
mangled filenames that browser and explorer downloads produce so you are told the exact
rename rather than left with a path that silently does not match.

Worth running before ApplyMethodsToAR6DB.ipynb in particular, where a missing or
misnamed file otherwise surfaces only after the database load.

Usage
-----
    python check_inputs.py
    python check_inputs.py --only ar6db gcb2025
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

INPUT_DIR = Path(__file__).parent / "input"


@dataclass
class Item:
    key: str
    filename: str
    note: str
    where: str
    aliases: list[str] = field(default_factory=list)  # names seen from real downloads
    auto: str = ""  # set if something else in the repo obtains this file


REGISTRY: list[Item] = [
    Item(
        key="ar6db",
        filename="AR6_Scenarios_Database_World_v1.1.csv",
        note="AR6 Scenarios Database, World region. Large, around 1 GB.",
        where="https://data.ece.iiasa.ac.at/ar6/ (account and terms acceptance required)",
    ),
    Item(
        key="ar6meta",
        filename="AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx",
        note="AR6 Scenarios Database metadata, sheet meta_Ch3vetted_withclimate.",
        where="https://data.ece.iiasa.ac.at/ar6/ (account and terms acceptance required)",
    ),
    Item(
        key="infiller",
        filename="ar6_emissions_vetted_infillerdatabase.csv",
        note="AR6 vetted infiller database. Cite doi:10.5281/zenodo.6390768, but the "
             "Zenodo record's files are restricted and the data is served from the "
             "AR6 Scenario Explorer.",
        where="https://data.ece.iiasa.ac.at/ar6/ (account and terms acceptance required)",
        aliases=[
            "1652361598937-ar6_emissions_vetted_infillerdatabase_"
            "10.5281-zenodo.6390768.csv",
            "1652361598937-ar6_emissions_vetted_infillerdatabase_"
            "10.5281-zenodo.6390768 (1).csv",
        ],
    ),
    Item(
        key="gcb2025",
        filename="Global_Carbon_Budget_2025_v0.7_plus_paper.xlsx",
        note="GCB 2025, sheet 'Global Carbon Budget', header row 21, used by "
             "CalcTCRE_eff.ipynb.",
        where="https://globalcarbonbudget.org/carbonbudget/",
        aliases=["Global_Carbon_Budget_2025.xlsx"],
    ),
    Item(
        key="gcb2025_hist",
        filename="Global_Carbon_Budget_2025_v0.3.xlsx",
        note="GCB 2025, sheet 'Historical Budget', header row 15, used by "
             "DrawSchematicPlots.ipynb. A DIFFERENT release from gcb2025 above; see "
             "the README on unifying these.",
        where="https://globalcarbonbudget.org/carbonbudget/",
    ),
    Item(
        key="gcb2023nfce",
        filename="GCB2023_NFCE_plotdata.csv",
        note="GCB 2023 national fossil emissions, World row.",
        where="https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023",
    ),
    Item(
        key="oscar_luc",
        filename="National_LandUseChange_Carbon_Emissions_2023v1.0.xlsx",
        note="OSCAR land-use change emissions, sheet 'OSCAR'. Used before 1959.",
        where="https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023",
        aliases=["National_LandUseChange_Carbon_Emissions_2023v1.0 (1).xlsx"],
    ),
    Item(
        key="ipcc_fig211a",
        filename="Temperature_IPCC_Figure2_11_panel_a.csv",
        note="IPCC AR6 WGI Figure 2.11a, four-dataset mean, 1850-2020.",
        where="https://catalogue.ceda.ac.uk/ (figure data are distributed per-figure)",
    ),
    Item(
        key="gistemp",
        filename="temperature_data.csv",
        note="NASA GISTEMP v4 global annual anomaly (J-D column). Used from 2021 on, "
             "aligned to the AR6 4-set mean over 2001-2020.",
        where="https://data.giss.nasa.gov/gistemp/",
        auto="downloaded and cached by load_temperature_data() in CalcTCRE_eff.ipynb",
    ),
]
# AERA-MIP_warming_cumemissions_20202050.csv is a derived extract committed to ./input/
# directly, so it is not checked here.


def status(item: Item) -> str:
    for name in [item.filename, *item.aliases]:
        path = INPUT_DIR / name
        if path.exists() and path.stat().st_size > 0:
            if name != item.filename:
                return f"RENAME from {name!r}"
            return "ok"
    return "auto" if item.auto else "MISSING"


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", metavar="KEY", help="restrict to these keys")
    args = ap.parse_args()

    items = REGISTRY
    if args.only:
        unknown = set(args.only) - {i.key for i in REGISTRY}
        if unknown:
            print(f"unknown key(s): {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        items = [i for i in REGISTRY if i.key in args.only]

    if not INPUT_DIR.is_dir():
        print(f"no {INPUT_DIR}/ directory. Create it and add the input files.")
        return 1

    results = [(i, status(i)) for i in items]
    width = max(len(i.key) for i, _ in results)
    for item, state in results:
        print(f"  {item.key:<{width}}  {state}")

    renames = [(i, s) for i, s in results if s.startswith("RENAME")]
    missing = [i for i, s in results if s == "MISSING"]
    auto = [i for i, s in results if s == "auto"]

    if renames:
        print("\nPresent under a download-mangled name. Rename to match the notebooks:")
        for item, state in renames:
            print(f"  {state.removeprefix('RENAME from ')}\n    -> {item.filename!r}")

    if auto:
        print("\nNot present, but obtained automatically:")
        for item in auto:
            print(f"  {item.filename}\n    {item.auto}")

    if missing:
        print("\nMissing. Download into ./input/ :")
        for item in missing:
            print(f"\n  {item.filename}")
            print(f"    {item.note}")
            print(f"    {item.where}")

    outstanding = len(renames) + len(missing)
    if outstanding:
        print(f"\n{outstanding} of {len(results)} inputs need attention.")
        return 1
    print(f"\nAll {len(results)} inputs in place.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
