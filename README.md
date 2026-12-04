# CarbonBudgetsCompared

Code and analysis for **"Comparing different recent estimates of the remaining carbon budget"**
(Lamboll, Silvy, Peters, Bauer, Rogelj and Matthews, in preparation).

The paper classifies four approaches to calculating a remaining carbon budget (RCB),
recomputes them on a common scenario database so they can be compared like with like,
and decomposes the differences between recently published estimates.

## Contents

| Notebook | Produces | Needs AR6 database | Runtime |
|---|---|---|---|
| `DrawSchematicPlots.ipynb` | Figure 1, the schematic of the four approaches. Writes `./output/Approach1.png` to `Approach4.png` and `./output/Approaches_combined.png` | yes, metadata from the first cells, full database for Approaches 3 and 4 | minutes |
| `ApplyMethodsToAR6DB.ipynb` | Table 1, the four approaches recomputed on the AR6 database with FaIR and MAGICC. Also Figure 2c and 2d, scenario eTCRE for C1 and C4 pathways | yes, throughout | minutes, the database load dominates |
| `CalcTCRE_eff.ipynb` | Figure 2a and 2b, historical eTCRE over varying periods. Also the whole-period eTCRE, the 2020 against 2025 vintage comparison, and the 35-year recalculation of Melnikova et al. Its final section compares exceedance and peak-warming budgets across AR6 scenarios | only from cell 32, the scenario comparison; everything above runs on observations | minutes |
| `plot_waterfall_of_change.ipynb` | Figure 3, the waterfall decomposing published estimates as deviations from AR6 WG1. Writes `rcb_waterfall.png`. Self-contained, all values are hard-coded constants at the top | no | seconds |

There is also one script, `check_inputs.py`, described under Input data below.

Add the input data that is not committed (see below), create an empty `./output/` directory, which
`DrawSchematicPlots.ipynb` writes to but does not create, then run each notebook top to bottom. They share
conventions but not state, and none depends on another having been run first. Note that
`plot_waterfall_of_change.ipynb` takes Table 1 differences as hard-coded numbers, so it must be updated by
hand if Table 1 changes.

## Input data

Inputs live in `./input/`. Most of the observational data is committed, so the observation-only parts of
the analysis run from a fresh clone apart from one file. The AR6 scenario data cannot be committed and must
be downloaded separately.

### Committed to this repository

| File | Contents | Source |
|---|---|---|
| `Global_Carbon_Budget_2025_v0.7_plus_paper.xlsx` | Global fossil and land-use change CO2 emissions from 1959, sheet `Global Carbon Budget` | Global Carbon Budget 2025, Friedlingstein et al., [doi:10.5194/essd-2025-659](https://doi.org/10.5194/essd-2025-659) |
| `National_LandUseChange_Carbon_Emissions_2023v1.0.xlsx` | Land-use change emissions before 1959, sheet `OSCAR` | OSCAR, GCB 2023 data supplement, [ICOS](https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023) |
| `IPCC_Figure2_11_panel_a.csv` | AR6 four-dataset mean of global surface temperature, 1850 to 2020 | IPCC AR6 WGI Figure 2.11a, [CEDA](https://catalogue.ceda.ac.uk/) |
| `temperature_data.csv` | GISTEMP v4 global annual anomaly, 1880 to 2025 | [NASA GISTEMP](https://data.giss.nasa.gov/gistemp/) |
| `AERA-MIP_warming_cumemissions_20202050.csv` | Per-model ratio of warming to cumulative emissions over 2020 to 2050, in K per 1000 PgC, for the AERA-MIP 1.5 and 2.0 degrees C experiments, with Median, Min and Max rows at the foot. Read by `ApplyMethodsToAR6DB.ipynb` | AERA-MIP, as used in Silvy et al. 2024, [doi:10.5194/esd-15-1591-2024](https://doi.org/10.5194/esd-15-1591-2024) |
| `AERA-MIP_warming_cumemissions_18502020.csv`, `AERA-MIP_warming_cumemissions_18502050.csv` | The same quantity over 1850 to 2020 and 1850 to 2050. Included for reference; no notebook reads them | as above |

The AERA-MIP values are per unit carbon; the notebooks divide by 3.664 to express them per 1000 GtCO2.

`temperature_data.csv` doubles as the GISTEMP cache. `load_temperature_data()` in `CalcTCRE_eff.ipynb`
reads it if present, so the committed vintage is what the analysis uses. Pass `refresh=True` to re-download
the current GISTEMP release, bearing in mind that this changes the post-2020 end of the spliced series below
and so every result that depends on it. `DrawSchematicPlots.ipynb` reads the file directly and never
downloads it.

If you use these files, cite them at their original sources above rather than at this repository.

### To download

| File | Used by | Source | Download |
|---|---|---|---|
| `AR6_Scenarios_Database_World_v1.1.csv` | all except the waterfall | AR6 Scenarios Database, Byers et al. 2022, [doi:10.5281/zenodo.5886912](https://doi.org/10.5281/zenodo.5886912) | [IIASA explorer](https://data.ece.iiasa.ac.at/ar6/), account required |
| `AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx` | `ApplyMethodsToAR6DB.ipynb`, `DrawSchematicPlots.ipynb` | as above | as above |
| `1652361598937-ar6_emissions_vetted_infillerdatabase_10.5281-zenodo.6390768.csv` | all except the waterfall | AR6 infiller database, [doi:10.5281/zenodo.6390768](https://doi.org/10.5281/zenodo.6390768) | [IIASA explorer](https://data.ece.iiasa.ac.at/ar6/), see note |
| `GCB2023_NFCE_plotdata.csv` | `CalcTCRE_eff.ipynb`, fossil emissions before 1959 | Global Carbon Budget 2023 national fossil emissions | [ICOS](https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023) |

The infiller database is opened under the name the AR6 explorer gives it, timestamp prefix included, so keep
that name rather than shortening it.

For both AR6 database files and the infiller database, the Zenodo DOI is the **citation**,
not the download route. Record 6390768 in particular carries restricted files behind a
login and an access request form, and states that the data is served from the AR6 Scenario
Explorer. All three come from the IIASA explorer, which needs an account.

Their terms also restrict redistribution of substantial parts of the data, so these three
files must not be committed to this repository or included in a Zenodo archive of it.

Browser downloads often append ` (1)` to a filename, which will then not match the path a notebook opens.

```
python check_inputs.py        # verify every input is present and correctly named
```

`check_inputs.py` does not fetch anything. It reports what is present, what is missing and where to get it,
and recognises common download-mangled names so it can report the exact rename needed. It exits non-zero
while anything needs attention. Worth running before `ApplyMethodsToAR6DB.ipynb`, where a bad path otherwise
surfaces only after the database load.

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
- The AR6 scenario files need a registered account, so obtaining them is a manual step that
  cannot be automated. `check_inputs.py` verifies them but cannot fetch them.

## Citation

If you use this code, please cite the paper (reference to follow on acceptance) and the
underlying data sources listed above, each at its own DOI. This includes the data files
committed to `./input/`, which are redistributed here for convenience only.

## Licence

MIT, see `LICENSE`.
