# CarbonBudgetsCompared

Code and analysis for **"Comparing different recent estimates of the remaining carbon budget"**
(Lamboll, Silvy, Peters, Bauer, Rogelj and Matthews, in preparation).

The paper classifies four approaches to calculating a remaining carbon budget (RCB),
recomputes them on a common scenario database so they can be compared like with like,
and decomposes the differences between recently published estimates.

## Contents

| Notebook | Produces | Runtime |
|---|---|---|
| `DrawSchematicPlots.ipynb` | Figure 1, the schematic of the four approaches. Writes `./output/Approach1.png` to `Approach4.png` and `./output/Approaches_combined.png` | minutes |
| `ApplyMethodsToAR6DB.ipynb` | Table 1, the four approaches recomputed on the AR6 database with FaIR and MAGICC. Also Figure 2c and 2d, scenario eTCRE for C1 and C4 pathways | minutes, the database load dominates |
| `CalcTCRE_eff.ipynb` | Figure 2a and 2b, historical eTCRE over varying periods. Also the whole-period eTCRE, the 2020 against 2025 vintage comparison, and the 35-year recalculation of Melnikova et al. | minutes |
| `plot_waterfall_of_change.ipynb` | Figure 3, the waterfall decomposing published estimates as deviations from AR6 WG1. Writes `rcb_waterfall.png`. Self-contained, all values are hard-coded constants at the top | seconds |

There is also one script, `check_inputs.py`, described under Input data below.

Add the input data, then run each notebook top to bottom. They share conventions but not state, and none depends on
another having been run first. Note that `plot_waterfall_of_change.ipynb` takes 
Table 1 differences as hard-coded numbers, so it must be updated by hand if Table 1 changes.

## Input data

Most input files are **not** included in this repository. They are either too large for
GitHub or are better cited at their own persistent identifier than redistributed here.
Place them in `./input/` with the filenames below.

```
python check_inputs.py        # verify every input is present and correctly named
```

**None of the inputs can be downloaded without a browser.** The two AR6 database files and
the infiller database need an IIASA account and acceptance of the database terms; the
Global Carbon Budget and ICOS files sit in dated release bundles whose URLs change; the
IPCC figure data are distributed per-figure. GISTEMP is the sole exception and
`CalcTCRE_eff.ipynb` already downloads and caches it on first run.

`check_inputs.py` therefore does not fetch anything. It reports what is present, what is
missing and where to get it, and it recognises the mangled filenames that browser and
explorer downloads produce, so a misnamed file is reported as an exact rename rather than
silently failing to match a path. It exits non-zero while anything needs attention. Worth
running before `ApplyMethodsToAR6DB.ipynb`, where a bad path otherwise surfaces only after
the database load.

| File | Source | Download |
|---|---|---|
| `AR6_Scenarios_Database_World_v1.1.csv` | AR6 Scenarios Database, Byers et al. 2022, [doi:10.5281/zenodo.5886912](https://doi.org/10.5281/zenodo.5886912) | [IIASA explorer](https://data.ece.iiasa.ac.at/ar6/), account required |
| `AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx` | as above | as above |
| `ar6_emissions_vetted_infillerdatabase.csv` | AR6 infiller database, [doi:10.5281/zenodo.6390768](https://doi.org/10.5281/zenodo.6390768) | [IIASA explorer](https://data.ece.iiasa.ac.at/ar6/), see note |
| `Global_Carbon_Budget_2025_v0.7_plus_paper.xlsx` | Global Carbon Budget 2025, Friedlingstein et al., [doi:10.5194/essd-2025-659](https://doi.org/10.5194/essd-2025-659) | [globalcarbonbudget.org](https://globalcarbonbudget.org/carbonbudget/) |
| `GCB2023_NFCE_plotdata.csv` | Global Carbon Budget 2023 national fossil emissions | [ICOS](https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023) |
| `National_LandUseChange_Carbon_Emissions_2023v1.0.xlsx` | OSCAR land-use change emissions, GCB 2023 data supplement (ICOS) | as above |
| `Temperature_IPCC_Figure2_11_panel_a.csv` | IPCC AR6 WGI Figure 2.11a, the four-dataset mean | [CEDA](https://catalogue.ceda.ac.uk/) |
| `temperature_data.csv` | NASA GISTEMP | cached automatically on first run |

One further file, `AERA-MIP_warming_cumemissions_20202050.csv`, is committed to `./input/`
rather than listed above. It holds per-model warming and cumulative emissions over 2020 to
2050 derived from AERA-MIP, as used in Silvy et al. 2024,
[doi:10.5194/esd-15-1591-2024](https://doi.org/10.5194/esd-15-1591-2024).

For both AR6 database files and the infiller database, the Zenodo DOI is the **citation**,
not the download route. Record 6390768 in particular carries restricted files behind a
login and an access request form, and states that the data is served from the AR6 Scenario
Explorer. All three come from the IIASA explorer, which needs an account.

Their terms also restrict redistribution of substantial parts of the data, so these three
files must not be committed to this repository or included in a Zenodo archive of it.

`load_temperature_data()` in `CalcTCRE_eff.ipynb` downloads GISTEMP and caches it to
`./input/temperature_data.csv`. Pass `refresh=True` to re-download.

Filenames above are exactly what the notebooks open. If you download by browser you may
get names with a trailing ` (1)`, or with a timestamp prefix from the AR6 explorer, which
will not match. `check_inputs.py` recognises these mangled names and reports the exact
rename needed.

### The observational temperature series

All three notebooks that use observed warming use one spliced series: the **AR6 four-dataset
mean** (Figure 2.11a) from 1850 to 2020, extended with **GISTEMP** aligned to it over
2001 to 2020. The AR6 mean sets the 1850-1900 baseline, which is where the assessed
baseline belongs, and GISTEMP supplies the years AR6 does not cover.

The alignment window matters more than it looks. The splice lands at 2021, so the window
sets where any relative trend between the two products appears. A recent overlap makes the
join continuous; an early overlap would force agreement over the least reliable part of the
GISTEMP record and push the intervening trend difference into a step at the join, which is
where the recent-warming signal and the 2020-against-2025 vintage comparison sit. Cell 13
of `CalcTCRE_eff.ipynb` reports the size of that step under both windows, in degrees and in
GtCO2.

Note that a single spliced series carries no observational uncertainty. The spread in
assessed recent warming across the four AR6 datasets is of order 0.05 degrees C, worth
roughly 110 GtCO2 of budget at an eTCRE of 0.465, so it is comparable to several of the
terms itemised in Figure 3.

## Conventions

Four conventions are applied consistently across the notebooks. Each affects the numbers
materially, so read them before changing anything. They are defined in a single
configuration cell near the top of `CalcTCRE_eff.ipynb` and `ApplyMethodsToAR6DB.ipynb`.

**Midpoint pairing of emissions and temperature** (`cumulative_midyear`). An annual-mean
temperature for year `y` reflects conditions around `y + 0.5`, so it is paired with
emissions accumulated to mid-year, `cumsum(E) - E/2`, rather than to the year end. This is
equivalent to trapezoidal integration of the annual series. It is exact both for a ratio of
differences, as in TCRE, and for a level read at a crossing, as in a budget. Pairing with
the year-end total instead overstates the exceedance budget by roughly half a year of
emissions, about 21 GtCO2 at 1.5 degrees C.

**Centred decadal means** (`SMOOTH_CENTRED = True`). All smoothed series use centred
10-year means, as in Cox et al. 2024. Centring changes no value, since `centred[i]` equals
`trailing[i+4]`, but it changes the year a value is attributed to. The decade 2016 to 2025
is labelled 2021 when centred and 2025 when trailing. The centred label is the honest one.

**Total CO2 excludes the cement carbonation sink.** Both `CalcTCRE_eff.ipynb` and
`DrawSchematicPlots.ipynb` form total CO2 as `fossil emissions excluding carbonation` plus
`land-use change emissions`. This is not GCB's own net total, which subtracts the
carbonation sink, so cumulative emissions here exceed GCB's headline figure by the
cumulative uptake.

**Truncate before smoothing** (`add_smoothed`). Any vintage analysis, for example
"what would this have looked like with data to 2020", must be truncated first and smoothed
second. A centred window at year `Y` draws on data up to `Y + 4`, so slicing an
already-smoothed series leaks later data into the endpoint. With data to 2020 the last
valid centred label is 2016, covering 2011 to 2020, which is the observational window used
by Cox et al.

**The peak-warming approach takes a column-wise maximum**, deliberately. Two different
maxima are wanted: peak warming on the temperature side, and the peak of cumulative CO2 on
the emissions side. Cumulative CO2 peaks at net zero, falling once emissions go net
negative, so its maximum is total emissions to net zero, which is what an avoidance budget
means. Peak warming generally comes later, so reading the whole row at peak warming would
drop the net-negative emissions in between.

## Environment

Python 3.10 or later, with:

```
pandas
numpy
matplotlib
scipy
seaborn
pyam-iamc
requests
openpyxl
```

`pyam-iamc` is used for loading and filtering the AR6 database. `openpyxl` is required for
the `.xlsx` inputs. `check_inputs.py` needs none of these and runs on a bare interpreter.

## Known limitations

- **The distributional row of Table 1 is not computed here.** It applies the TCRE and ZEC
  values of each model to the framework of Lamboll et al. 2023, which lives outside this
  repository. Since that row is the reference against which the other approaches are
  differenced, reproducing Table 1 in full requires that code as well.
- There are no automated tests. The conventions above are documented in comments at their
  definitions rather than enforced.
- Notebook outputs are committed. Treat them as indicative, and rerun before citing any
  number, since a stored output can predate an edit to the cell above it.
- Obtaining the inputs is a manual step and cannot be automated, because the AR6 files
  require a registered account. `check_inputs.py` verifies them but cannot fetch them.

## Citation

If you use this code, please cite the paper (reference to follow on acceptance) and the
underlying data sources listed above, each at its own DOI.

## Licence

MIT, see `LICENSE`.
