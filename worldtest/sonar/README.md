# Do the depth estimates agree with boat surveys?

**Zeel Patel · follow-up to the [paired-season optical screen](../README.md)**

A 100 m model cell at Glaciar Viedma implies **398.01 m** of water below the nominal lake level. In that cell, **13 published soundings range from 811.19 to 864.99 m**, with a median of **848.44 m**. A sounding 1.86 m from the cell center measures 859.61 m. Five records fall within 25 m of the center, and all 13 fall inside the historic glacier outline. The center is at −49.5239687°, −73.0143691°, native row 518, column 345 of RGI60-17.05076.

This is a different question from the above-water screen. Here both the lake survey and the model put the bed well underwater, but their depths differ substantially. The field observations were published by **Masahiro Minowa, Marius Schaefer and Pedro Skvarca**. This analysis joins their measurements to the model grid. The survey authors have not reviewed this analysis.

[All 488 matched cells](depth.csv) · [Join code](depth.py) · [Survey data](https://doi.org/10.5281/zenodo.7112456) · [Published field methods, §3.1](https://doi.org/10.1017/jog.2023.42)

## How often did they disagree?

Each matched cell receives equal weight. A positive difference means that the observed water was deeper than the implied depth. Both positive and negative differences occur.

| Survey area | Positive records matched | Matched cells | Median difference | Range of cell differences |
| --- | ---: | ---: | ---: | ---: |
| Lago Viedma | 4,876 | 219 of 469 | +118.80 m | −224.40 to +504.28 m |
| Brazo Upsala | 6,677 | 269 of 768 | +49.35 m | −172.82 to +266.00 m |

The largest Viedma difference, +504.28 m, is at row 520, column 349. The nearest sounding there lies 26.31 m from the center. The example above is the largest Viedma difference after requiring at least five soundings, one within 25 m of center, and a full 3 × 3 neighborhood passing the paired optical and model filters. This stricter subset has 87 Viedma cells with a median difference of +158.53 m, and 102 Upsala cells with a median of +110.55 m.

One of the nine above-water flags overlaps this survey. At row 497, column 355, the model implies a bed 88.29 m above the reference level. Seven records in that footprint have median depth 351.61 m. **This is a poor spatial match.** Only one record is inside the historic outline and no record is closer than 46.72 m to the center. The model footprint only partly overlaps the historic outline. There is no matching in-cell sounding at the +227.14 m peak.

## Reproduction and limits

Run `python depth.py` from this directory after installing [the parent dependencies](../requirements.txt). Run `python depth.py --online` to also compare both uncompressed survey CSVs byte-for-byte with Zenodo. The two compressed inputs preserve the original bytes.

1. Use the two survey files in the dataset corresponding to glaciers in the frozen paired-season sample. Read published WGS84 latitude, longitude and depth, dropping nonfinite and nonpositive depths. There are 17,599 positive records at Viedma and 12,713 at Upsala. Project each location to the model UTM grid. Retain only records inside a qualifying cell by flooring row and column coordinates. Do not interpolate.
2. Calculate implied water depth as nominal lake level minus the implied model bed. Use 250 m at Viedma and 185 m at Upsala as in the [parent analysis](../README.md). Subtract the implied depth from the median surveyed depth in each cell. The Viedma-only outline count uses the parent RGI polygon. Upsala has no outline count in this packet.
3. For cells with a fully qualifying 3 × 3 neighborhood, test sensitivity by using the shallowest sounding in the cell, reducing it by 3.7%, allowing 10 m for lake reference differences, and subtracting the largest implied depth plus its reported thickness uncertainty among the nine model cells. The result is still above 100 m for **20 of 150** interior Viedma cells and **6 of 179** interior Upsala cells. It is +319.44 m at the example cell. These are exploratory stress choices, without a probabilistic interpretation.
4. The field paper reports boat surveys in 2017–2020 at Viedma and 2019–2020 at Upsala, several meters of horizontal uncertainty, and a prior depth error estimate of 5.7 m or 3.7%. Model and survey epochs differ. Neighboring readings, repeated tracks and adjacent cells are correlated. We cannot establish independence from model training data. Narrow tracks sample part of a cell and steep terrain can make a within-cell comparison misleading. These differences do not identify a unique error source or validate any corrected terrain.

**Attribution.** Minowa, Schaefer and Skvarca (2023), [Water depth observed in front of lake-terminating glaciers in Patagonia](https://doi.org/10.5281/zenodo.7112456), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The survey CSVs are compressed, and the derived table filters, projects, aggregates and compares the measurements. IceBoost and satellite data credits and limitations are in the [parent analysis](../README.md).

## Locate the 13 soundings directly

Run `python center.py` in this directory. It re-reads the Viedma CSV, projects each nearby record using GDAL and selects the 100 m square centred at UTM 18S 643700 E, 4512400 N. [Individual positions](observations.csv) include one-based source line numbers. Record 3501 is 1.863 m from centre in map coordinates. Positional uncertainty exceeds the precision of that computed distance.

The [wider stress test](neighbourhood.csv) expands the search until the model lacks a complete square of finite positive thickness and finite uncertainty. At 19 × 19 cells the deepest predicted value plus corresponding uncertainty, maximised jointly, is 465.69 m. The stress gap remains 305.48 m. The enlarged square does not require every neighbouring cell to pass the optical screen.
