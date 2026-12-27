# Half a kilometre down

**Zeel Patel · 27 December 2026 · Version 2.1.0**

[Interactive story](https://kapersky1337.github.io/vitus-seven/deep.html) · [Versión en español](https://kapersky1337.github.io/vitus-seven/profundidad.html) · [Film](https://kapersky1337.github.io/vitus-seven/atlas/depth.mp4) · [Video en español](https://kapersky1337.github.io/vitus-seven/atlas/profundidad.mp4)

![Depths at a single Viedma cell](cover.jpg)

The median boat sounding reaches half a kilometre in 121 of 475 matched cells. At least one sounding reaches that depth in 146 of them. Neither glacier reconstruction implies water that deep in any of them. Each survey value is the median of all qualifying soundings in the cell. Both model values are estimates inferred from historical glacier data. This is a local test of how well these grids can represent terrain beneath recently exposed lake water. Do not use it for navigation.

**The deep water was already known.** [CONICET reported it in 2022](https://www.conicet.gov.ar/revelan-que-el-lago-mas-profundo-de-america-esta-en-la-patagonia/). The contribution here is the cell-by-cell comparison, the sensitivity tests and the connection to published radar measurements.

## The denominator matters

| Comparison | Cells | Boat readings | Median depth ≥500 m | IceBoost ≥500 m | Farinotti ≥500 m |
|---|---:|---:|---:|---:|---:|
| Lago Viedma | 215 | 4,727 | 38 | 0 | 0 |
| Brazo Upsala, Lago Argentino | 260 | 6,589 | 83 | 0 | 0 |
| Combined | 475 | 11,316 | 121 | 0 | 0 |
| Interior subset | 329 | 7,839 | 100 | 0 | 0 |
| Interior with closer sampling | 189 | 5,780 | 68 | 0 | 0 |

The first [IceBoost and sonar comparison](../worldtest/sonar/) contained 488 cells. The [paired model comparison](../othermodel/) excludes 13 without positive Farinotti thickness. Each 100 m footprint counts once. The interior subset requires all eight neighbours to meet the original water and IceBoost criteria. Closer sampling adds at least five measurements, with one within 25 m of the centre. The samples overlap. They are not independent trials or a random sample of lakes.

The interface starts at an exploratory round threshold picked after seeing the data. [The complete sweep](sweep.csv) reports counts in 5 m increments. At 400 m, the same 475 cells give 208 for the boat, 20 for IceBoost and zero for Farinotti. At 500 m, even the shallowest measurement reaches the line in 103 cells. In 350 of the 475 cells the median sounding is deeper than both estimates. Elsewhere it is at or below one or both. [Inspect all 475](comparison.csv).

## How the estimates work

Subtract the historical ice thickness from each model’s paired surface elevation. Convert IceBoost heights using its supplied geoid. Subtract the resulting elevation from 250 m at Viedma or 185 m at Upsala. Negative implied depth means the bed sits above the reference. The Farinotti archive describes metres above sea level without specifying a geoid. These lake levels are nominal. Treating a glacier reconstruction as an estimate of lake depth assumes grounded ice and a stable bed. The test cannot isolate the roles of floating ice, sparse measurements, terrain smoothing, glacier change or surface and reference errors.

The opening illustration shows the square with the highest survey median. At [R518C345](https://kapersky1337.github.io/vitus-seven/deep.html?cell=Viedma-R518C345#map) the two derived values are 18.33 m and 398.01 m. [Thirteen soundings](../worldtest/sonar/observations.csv) have a median of 848.44 m. Five share the same depth and nearby returns are correlated. This square already appeared in [version 1.1](../STUDY.md). It cannot represent the typical discrepancy. The drawn boat and mountains illustrate scale. The pulse uses an illustrative time scale. The maps are georeferenced Sentinel-2 true-colour images of the area after the surveys.

## Can the surface height explain it?

[Use the slider](https://kapersky1337.github.io/vitus-seven/deep.html#geometry) or [check the geometric calculation](../othermodel/GEOMETRY.md). If historical ice extended from a persistent bed to at least the lake level at survey time, the ice had to be at least as thick as the water above that bed. This is a conditional comparison of thickness and measured water depth. It needs no numerical lake height. The third thickness source is the four-pixel mean from [Millan et al.](https://doi.org/10.1038/s41561-021-00885-z) for each fully covered 100 m square. See [sampling details and source terms](../othermodel/#attribution-and-rights).

## Ways to challenge the result

- [Both models](../othermodel/stress.csv). Restrict the 329 interior cells to 324 with full model support in a 3 × 3 neighbourhood. Reduce the shallowest sounding by 3.7%, then compare it with the maximum estimated depth in each block plus 10 m. IceBoost additionally gets its own thickness uncertainty before maximising. There is no comparable uncertainty band for the paired Farinotti grids. The 500 m split persists in 70 cells. An additional 25 m allowance on both model outputs leaves 57. These choices do not define a confidence interval.
- [Track coverage](../distance/). The [978 consecutive Upsala rows](https://kapersky1337.github.io/vitus-seven/deep.html#readings) all fall within 27 of the 475 paired cells. The endpoints are 1,227 m apart. Boat depths range from 501.06 to 573.70 m. The corresponding estimates range from 144.68 to 209.16 m for Farinotti and 304.82 to 408.36 m for IceBoost. Source order does not certify a single continuous voyage. Spatial aggregation and larger grid shifts are reported separately.
- [Helicopter comparison](../helicopter/). At Viedma and Upsala, median bed residuals reverse sign between places sampled by helicopter radar and places sampled by boat sonar. This comparison uses IceBoost alone. The 1,215 m versus 423 m relief illustration compares two deliberately selected cells 17.41 km apart. No surveyed path connecting them is implied. Radar can miss the deepest ice and the two groups cover different locations. The helicopter comparison does not establish a glacier-wide bias or the cause of the Alaska finding.

## Reproduction

From the repository root install `requirements.txt` in a clean Python 3.14 environment, then run `python replay_study.py`. That script recomputes results in a temporary copy, including the two-model comparison and the separate sensor tests. The comparison page is prebuilt. The [visual source](source/) includes the bilingual templates, film generator and browser tests. [prepare.py](prepare.py) rebuilds the site table and sweep. [maps.py](maps.py) is a separate online download requiring Pillow. It reads only the selected 20 m overview tiles from the date-specific Sentinel-2 TCI archives. Output map coordinates are WGS84 UTM zone 18S. The JPGs begin at 638240 E, 4520160 N (Viedma) and 616640 E, 4474260 N (Upsala). Centred over their 100 m locations, the squares use the image coordinates 143 + 5 × east and 143 + 5 × south in pixels.

The field and model dates differ. The two models share underlying information and we have not established independence from training or calibration data. The numerical replay is a check of calculations. This self-published study has not received external scientific review. Project direction by Zeel Patel. AI tools supported implementation, data analysis and drafting.

## Sources and reuse

- Boat data by Minowa, Schaefer and Skvarca, [Zenodo](https://doi.org/10.5281/zenodo.7112456), CC BY 4.0. [Field paper](https://doi.org/10.1017/jog.2023.42). Measurements filtered, projected and aggregated by cell.
- Farinotti, Huss, Fürst, Landmann, Machguth, Maussion and Pandit (2019), [A consensus estimate for the ice thickness distribution of all glaciers on Earth](https://doi.org/10.1038/s41561-019-0300-3). [ETH Zurich data](https://doi.org/10.3929/ethz-b-000315707), CC BY-NC-SA 4.0. Matched historical surface and ice thickness using archived grid values.
- Maffezzoli et al., [IceBoost v2.0](https://doi.org/10.1038/s41597-026-07744-9). [Data](https://doi.org/10.5281/zenodo.17724512), CC BY 4.0. Reconstructed bed heights and depths.
- Koch et al., [helicopter ground-penetrating radar survey](https://doi.org/10.5281/zenodo.24973993), CC BY 4.0. Paired elevation calculation described in [helicopter](../helicopter/).
- Contains modified Copernicus Sentinel data (2026). [Imagery and model provenance](../worldtest/README.md). The two true-colour map excerpts are from 21 January 2026 at Viedma and 22 March 2026 at Upsala.
- Derived comparisons, visualisations and films in this atlas are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Credit Zeel Patel and the appropriate source teams. Source materials retain their own terms. Link to this work for commercial editorial coverage or seek appropriate permission before reproducing licensed material.

[Report a correction or replication](https://github.com/Kapersky1337/vitus-seven/issues)
