# Viedma from a helicopter and a boat

**Zeel Patel · Two survey methods, one 100 m glacier grid**

A helicopter flew over ice. A boat crossed water 17.41 km away. The two sets of field measurements imply about **1,215 m of elevation change** between two selected cells at Glaciar Viedma. The paired IceBoost surface and thickness bands give **423 m** at the same cells. The two endpoints were selected for large discrepancies after looking at the data. There is no measured profile connecting them.

|Cell in RGI60-17.05076|Observations|Survey-derived bed|Model-derived bed|Survey minus model|
|---|---:|---:|---:|---:|
|R400C217, 49.4207815° S, 73.1950445° W|52 helicopter radar picks|+631.77 m|+290.44 m|+341.33 m|
|R518C345, 49.5239687° S, 73.0143691° W|13 boat soundings|−583.14 m|−132.71 m|−450.43 m|
|Difference in elevation| |1,214.91 m|423.15 m|791.76 m|

[Endpoint calculations](contrast.csv) · [Stress tests](stress.csv) · [All radar cells](flight.csv) · [All sonar cells](../worldtest/sonar/depth.csv) · [Source files and checksums](sources.json)

## Heights and dates

The model bed is the IceBoost v2.0 WGS84 ellipsoid surface minus thickness. The GPR bed is each published EGM96 bed elevation plus its point geoid height, recovering WGS84 ellipsoid height. Use acquisition-date observations from the processed CSV. The separate year-2000 reconstructed bed map is unused.

On 6 April 2022 the airborne radar estimates gave a median thickness of 290.57 m in the featured cell. The model thickness is 692.10 m. The surface observed on the flight was already about 60.2 m lower than the model surface. Comparing bed elevations accounts for that difference. The nearest published radar pick is line 97296 including the header, 18.62 m from the cell centre. The lake median depth is 848.44 m. Following the [boat comparison](../worldtest/sonar/), subtract that depth from a nominal 250 m lake level plus the cell's 15.30 m geoid height. No simultaneous lake elevation is available from those CSV rows. Using the 252 m lake level in the radar record still gives a 789.76 m discrepancy.

These are different epochs and footprints. The lake observations were collected in 2017–2020. The radar observations refer to 2022 or 2024. Model inputs come from still other dates. The comparison assumes a persistent bed and geographically comparable measurements. It does not establish the cause, the glacier-wide mean or a new depth record. [CONICET had already reported a trough of about 900 m in 2022](https://www.conicet.gov.ar/revelan-que-el-lago-mas-profundo-de-america-esta-en-la-patagonia/).

## How common is the change of sign?

One median per occupied cell, then one median across those cells. Positive residuals in this table mean the field-based bed is higher than the model bed. Signs for the boat records are reversed relative to the [depth table](../worldtest/sonar/depth.csv), which uses positive depths downwards.

|Area|Radar cells|Radar median residual|Boat cells|Boat median residual|
|---|---:|---:|---:|---:|
|Viedma|803|+168.30 m|219|−118.80 m|
|Upsala|560|+79.97 m|269|−49.35 m|
|Perito Moreno|1,354|+58.95 m|Not tested| |

Across three glaciers the processed file contains 116,070 picks by direct row count. This equals the sum of the three individual counts, ten higher than the total in the dataset description. The per-cell comparison uses all rows with their recorded glacier labels. See [all samples and two narrower choices](summary.csv) and [signed group comparisons](cohort.csv). Values are correlated along survey tracks. The two survey types sample different terrain and the optical filters apply only to the water comparison. A sign difference between groups does not imply a discontinuity at the ice edge.

## Selection and sensitivity

- The core radar sample requires at least 20 picks and a full 3 × 3 neighbourhood with finite modeled bed, positive thickness and finite reported thickness uncertainty. The restricted radar sample further requires full 5 × 5 coverage, a pick within 25 m of centre and all picks more than 1 km from the nearest reference point tagged in the model file. Tagged points cannot establish the full training history.
- The Viedma radar example maximises the remaining 5 × 5 discrepancy among 304 restricted radar cells. The earlier boat example maximises the native depth discrepancy among 87 Viedma cells with a fully screened 3 × 3 neighbourhood, at least five soundings and at least one within 25 m of centre. No distance threshold between the two endpoints was imposed.
- To reduce the discrepancy, at the upper site take the **lowest** observed bed after subtracting each pick's reported thickness uncertainty. Compare with the **highest** model bed after adding the corresponding model thickness uncertainty within a square. At the lower site take the shallowest sounding, reduce that depth by 3.7% and raise the lake reference by 10 m. Use the **lowest** model bed after subtracting model uncertainty in the square. Add the two remaining gaps. For 3 × 3, 5 × 5 and 11 × 11 squares the results are 562.97, 506.91 and 334.49 m. This direct ellipsoid calculation differs slightly from using a separate geoid at every neighbouring cell.
- These are sensitivity choices, without a confidence interpretation. Radar visibility, interpretation, off-track reflections, different time periods, surface errors and model structure remain potential explanations. The radar team reports bed returns on only 59% of flight distance. Their [methods preprint](https://doi.org/10.5194/essd-2025-678) reports poor central coverage at Viedma. Thicker, harder-to-sound ice can be systematically missing. The observed picks cannot represent unobserved ice.

## Reproduce and credit

From the release root, run the following in order after the [boat and optical comparisons](../worldtest/README.md). The frozen inputs are sufficient for both commands.

```sh
python helicopter/flight.py
python helicopter/relief.py
```

Both methods assign points to containing 100 m cells in WGS84 UTM zone 18S. The columns h, b and s stand for thickness, bed and surface in metres. In flight.csv, h differences use model minus observed thickness, b and s differences use observed minus model height. The floor columns are stress calculations. The native grids use zero-based row and column. To refresh inputs, run pack.py by absolute path from an empty scratch directory. It reads the public sources and writes the packet alongside the script. Verify source hashes before comparing versions.

- Koch, Berkhoff, Blindow, Farías-Barahona, Skvarca, Fürst and Braun, [ground-penetrating radar survey](https://doi.org/10.5281/zenodo.24973993), 8 December 2026 version, CC BY 4.0. The original processed CSV is compressed as survey.csv.gz.
- Maffezzoli et al., [IceBoost](https://doi.org/10.5281/zenodo.17724512), CC BY 4.0. Derived from three RGI62 viewer GeoTIFFs labeled ICEBOOST v2.0 model, dated 7 November 2025. The NPZ files retain three bands, the northwest corner and tagged reference locations. See [model details and data credits](../worldtest/README.md).
- Minowa, Schaefer and Skvarca, [water-depth surveys](https://doi.org/10.5281/zenodo.7112456), CC BY 4.0. [Peer-reviewed field methods](https://doi.org/10.1017/jog.2023.42). The original survey teams collected the data. External human review of the new joins and interpretation remains pending.
