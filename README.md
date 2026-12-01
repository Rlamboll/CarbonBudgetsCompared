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

There is also one script, `fetch_inputs.py`, described under Input data below.

Add the input data, then run each notebook top to bottom. None of them depends on
another having been run first, other than requiring input data. Note that `plot_waterfall_of_change.ipynb` takes 
Table 1 differences as hard-coded numbers, so it must be updated by hand if Table 1 changes.

## Input data

Most input files are **not** included in this repository. They are either too large for
GitHub or are better cited at their own persistent identifier than redistributed here.
Place them in `./input/` with the filenames below.

```
python fetch_inputs.py            # download what can be downloaded, report the rest
python fetch_inputs.py --list     # show what is present and what is missing
```

The script needs only the standard library. It downloads NASA GISTEMP and HadCRUT5
directly, and resolves the AR6 infiller database through the Zenodo API so that the
filename does not have to be hard-coded, checking the md5 that Zenodo supplies. Downloads
are streamed to a `.part` file and renamed only on success, so an interrupted run does not
leave a truncated file that reads as complete.

The remaining files cannot be fetched without a browser: two sit behind registration, two
are inside dated supplement bundles, and one is distributed per-figure. For each of these
the script prints the target filename, the sheet or column the notebooks expect, and the
page to get it from. It exits non-zero while anything is missing.

| File | Source | Download |
|---|---|---|
| `AR6_Scenarios_Database_World_v1.1.csv` | AR6 Scenarios Database, Byers et al. 2022, [doi:10.5281/zenodo.5886912](https://doi.org/10.5281/zenodo.5886912) | [IIASA explorer](https://data.ece.iiasa.ac.at/ar6/) |
| `AR6_Scenarios_Database_metadata_indicators_v1.1.xlsx` | as above | as above |
| `ar6_emissions_vetted_infillerdatabase.csv` | AR6 infiller database, [doi:10.5281/zenodo.6390768](https://doi.org/10.5281/zenodo.6390768) | `fetch_inputs.py` |
| `Global_Carbon_Budget_2025.xlsx` | Global Carbon Budget 2025, Friedlingstein et al., [doi:10.5194/essd-2025-659](https://doi.org/10.5194/essd-2025-659) | [globalcarbonbudget.org](https://globalcarbonbudget.org/carbonbudget/) |
| `GCB2023_NFCE_plotdata.csv` | Global Carbon Budget 2023 national fossil emissions | [ICOS](https://www.icos-cp.eu/science-and-impact/global-carbon-budget/2023) |
| `National_LandUseChange_Carbon_Emissions_2023v1.0.xlsx` | OSCAR land-use change emissions, GCB 2023 data supplement (ICOS) | as above |
| `Temperature_IPCC_Figure2_11_panel_a.csv` | IPCC AR6 WGI Figure 2.11a, the four-dataset mean | [CEDA](https://catalogue.ceda.ac.uk/) |
| `HadCRUT.5.0.2.0.analysis.summary_series.global.annual.csv` | Met Office Hadley Centre, HadCRUT5 | `fetch_inputs.py` |
| `temperature_data.csv` | NASA GISTEMP | `fetch_inputs.py`, or cached on first run |

One further file, `AERA-MIP_warming_cumemissions_20202050.csv`, is committed to `./input/`
rather than listed above. It holds per-model warming and cumulative emissions over 2020 to
2050 derived from AERA-MIP, as used in Silvy et al. 2024,
[doi:10.5194/esd-15-1591-2024](https://doi.org/10.5194/esd-15-1591-2024).

The Zenodo DOI for the AR6 Scenarios Database is the citation rather than the download
route. The database files themselves come from the IIASA explorer, which needs an account
and acceptance of the terms of use, so they cannot be scripted.

GISTEMP has two routes, deliberately. `load_temperature_data()` in `CalcTCRE_eff.ipynb`
fetches it over the network and caches it to `./input/temperature_data.csv`, so that
notebook runs whether or not the script has been used. Pass `refresh=True` to re-download.

Note that filenames here are the cleaned versions. If you download by browser you may get
names with a trailing ` (1)`, which will not match. `fetch_inputs.py` recognises these
mangled names and reports the rename needed rather than downloading a second copy.

## Conventions

Three conventions are applied consistently and are worth understanding before changing
anything, because each was introduced to fix a specific bias. They are defined in a single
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

**Truncate before smoothing** (`add_smoothed`). Any vintage analysis, for example
"what would this have looked like with data to 2020", must be truncated first and smoothed
second. A centred window at year `Y` draws on data up to `Y + 4`, so slicing an
already-smoothed series leaks later data into the endpoint. With data to 2020 the last
valid centred label is 2016, covering 2011 to 2020, which is the observational window used
by Cox et al.

One further point that is deliberate and should not be "corrected": the peak-warming
approach takes a **column-wise** maximum. Two different maxima are wanted, peak warming for
the temperature side and the peak of cumulative CO2 for the emissions side. Cumulative CO2
peaks at net zero, since it falls once emissions go net negative, so its maximum is total
emissions to net zero, which is what an avoidance budget means. Peak warming generally
falls later, so taking the row at peak warming would drop the net-negative emissions in
between.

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
the `.xlsx` inputs. `fetch_inputs.py` needs none of these and runs on a bare interpreter.

## Known limitations

- **The distributional row of Table 1 is not computed here.** It applies the TCRE and ZEC
  values of each model to the framework of Lamboll et al. 2023, which lives outside this
  repository. Since that row is the reference against which the other approaches are
  differenced, reproducing Table 1 in full requires that code as well.
- There are no automated tests. The conventions above are documented in comments at their
  definitions rather than enforced.
- Notebook outputs are committed. Treat them as indicative, and rerun before citing any
  number, since a stored output can predate an edit to the cell above it.
- The download URLs in `fetch_inputs.py` are not covered by any test and will rot. When one
  breaks, the script reports the landing page so the file can still be found by hand.

## Citation

If you use this code, please cite the paper (reference to follow on acceptance) and the
underlying data sources listed above, each at its own DOI.

## Licence

MIT, see `LICENSE`.
