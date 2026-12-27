# Two glacier grids, one boat survey

**Zeel Patel · Patagonia · 27 December 2026**

The question is whether two historical ice reconstructions imply the depth of the water now occupying those mapped footprints. At Viedma and Upsala, 475 previously screened 100 m cells contain positive ice thickness in both products and at least one boat sounding. In **121 of these cells**, the median sounding exceeds 500 metres. **Neither paired reconstruction implies a depth over 500 metres in any of the 475.**

These are selected cells at two retreating glacier margins. The survey is independent field evidence, but we have not established independence from all training or calibration data. Neither product was designed as a modern lake chart. The result cannot establish that either map is generally inaccurate or that the measured change is caused by glacier retreat.

[Comparison in every cell](comparison.csv) · [Summary by lake](summary.csv) · [Original boat survey comparison](../worldtest/sonar/) · [Stress test](stress.csv)

## Use exactly the same ground

Keep the 488 cells from the [original two-lake analysis](../worldtest/sonar/depth.csv), including 13 that lack positive Farinotti thickness. Only the 475 with positive coverage in both enter the paired counts. This comparison uses **each product's own surface and thickness**. Both 100 m lattices align exactly in EPSG:32718. Their row and column numbering differs. We record both in [the source table](inputs.csv). Every cell gets the same weight, even when crossed by more than one track. All 121 of the initial survey medians above 500 m survive the coverage restriction. The threshold was chosen after inspecting the data.

|Area|Cells|Soundings|Survey medians >500 m|Deepest IceBoost estimate|Deepest Farinotti estimate|
|---|---:|---:|---:|---:|---:|
|Lago Viedma|215|4,727|38|405.64 m|62.86 m|
|Brazo Upsala|260|6,589|83|461.09 m|234.08 m|
|Both|475|11,316|121|461.09 m|234.08 m|

Use nominal lake levels of 250 m at Viedma and 185 m at Upsala from [the original reference list](../worldtest/README.md). Subtract the inferred bed height from lake level. For IceBoost, the archived bed used here is the WGS84 surface minus its geoid height and ice thickness. For Farinotti, subtract ice thickness directly from the supplied sea-level surface height. Item 5 of the [archive README](https://www.research-collection.ethz.ch/server/api/core/bitstreams/06952fe7-eb76-4a18-b844-80ed8a7483c1/content) states that the surface grids are in metres above sea level and intended for computing bed topography by subtraction. The README does not name a vertical datum beyond that. Negative implied depths are kept as diagnostic signs of a bed above the reference water level.

At **49.5239687° S, 73.0143691° W**, the 13 soundings have a median depth of **848.44 m**. The 100 m footprint is IceBoost R518C345 and Farinotti R520C347. For Farinotti, a 438.00 m surface minus 206.33 m of ice gives a bed at 231.67 m, implying only **18.33 m** of water. IceBoost implies **398.01 m**. This unusually large contrast is an illustration selected after inspecting the survey. The median of survey minus implied depth over the 475 cells is +88.22 m for IceBoost and +288.69 m for Farinotti.

A historical reconstruction can imply the wrong water depth because of errors in surface height, ice thickness, assumptions about grounding and water beneath floating ice, moving margins, horizontal or vertical registration, or point sampling on steep terrain. Survey tracks and adjacent cells are correlated. These tests do not establish the dominant cause or make a prediction of lake formation.

## A deliberately unfavourable test

All 329 cells with a complete screened 3 × 3 neighbourhood also have positive central coverage in the second model. In 100 of them the median observed depth exceeds 500 m. Require positive model support in every neighbouring cell in both products, reducing the comparison to 324. For each retained cell:

1. Start with the **shallowest** of its soundings and reduce it by 3.7%.
2. For each model, find the maximum implied depth in the entire 3 × 3 block and add 10 m for the reference level. Add the IceBoost thickness uncertainty at each node before taking its maximum. There is no equivalent band in the paired Farinotti files.
3. Ask whether the reduced sounding still exceeds 500 m while both adjusted model estimates stay below 500 m.

All 70 cells whose reduced shallowest sounding still exceeds 500 m meet that test. A 5 × 5 model block retains 312 fully covered cases. Of the 70 still above 500 m by the sounding rule, 68 meet the stricter comparison. The result depends on these chosen allowances. On the 3 × 3 test an additional uniform 25 m added to both model estimates leaves 57, and an extra 50 m leaves 25. These are exploratory stress choices, without a confidence interpretation. See [the replay](stress.py) and [the neighbourhood maxima](adjacent.csv).

## Substituting thickness only

The **hybrid** columns in the comparison table keep the IceBoost surface fixed and change only the ice thickness. We included the mean of four positive Millan 50 m values whose centres are 25 m from the 100 m centre along each axis. This uses only the July 23 regional file identified below. It cannot reconstruct a published Millan bed, and it should not be used to rank the models.

There are 472 cells with complete inputs for both substitutions. The Farinotti substitution yields zero depths over 500 m. The Millan substitution yields 65, all at Upsala. Twelve coincide with survey medians over 500 m. The other 53 fall elsewhere. Model choice can change both how much deep water is inferred and where it appears.

## Reproduce

Run from the repository root with the [project dependencies](../requirements.txt). The numerical checks need no network access.

```sh
python othermodel/compare.py
python othermodel/stress.py
```

To reconstruct the underlying sampled inputs, start in a new scratch directory. Run the absolute paths to `sources.py` then `extract.py`. Run `compare.py` to rebuild the paired table, followed by `neighbours.py` and `stress.py`. The source code uses byte ranges to retrieve four TIFF files from the original ETH Zurich archives. Python's ZIP reader checks the CRC of each extracted member. The Millan regional tile is approximately 30 MB. [Checksums](sources.csv) record exact file identities. The paired comparison is based on the survey medians retained in the published table. The [underlying survey join](../worldtest/sonar/depth.py) is independently replayable.

## Attribution and rights

- Farinotti, Huss, Fürst, Landmann, Machguth, Maussion and Pandit (2019). [A consensus estimate for the ice thickness distribution of all glaciers on Earth](https://doi.org/10.1038/s41561-019-0300-3). [ETH Zurich data](https://doi.org/10.3929/ethz-b-000315707), RGI version 6.0, IDs RGI60-17.05076 and RGI60-17.00172, archives `surface_DEMs_RGI60.zip` (nested region 17) and `composite_thickness_RGI60-17.zip`. Use the [repository licence](https://www.research-collection.ethz.ch/entities/researchdata/23bc92d0-aa11-48b8-b6ca-69c5dcf0de6b) for the data. Samples, coordinates, depth comparisons, derived tables and figures using these data are provided under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Changes consist of sampling, alignment, subtraction and aggregation. Retain attribution, use noncommercially and share adaptations under the same terms.
- Maffezzoli et al., [IceBoost v2.0](https://doi.org/10.1038/s41597-026-07744-9), [data](https://doi.org/10.5281/zenodo.17724512). Minowa, Schaefer and Skvarca (2023), [soundings](https://doi.org/10.5281/zenodo.7112456) and [measurement methods](https://doi.org/10.1017/jog.2023.42). These original data retain [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [parent analysis](../worldtest/README.md) documents site selection and all source credits. Contains modified Copernicus Sentinel data (2025–2026).
- Sensitivity calculation only. Millan, Mouginot, Rabatel and Morlighem (2022), [Ice velocity and thickness of the world's glaciers](https://doi.org/10.1038/s41561-021-00885-z). [Specific OGGM-hosted TIFF](https://cluster.klima.uni-bremen.de/~oggm/velocities/millan22/thickness/RGI-17/THICKNESS_RGI-17.7_2021July23.tif). The original raster is not redistributed. Its rights remain with the producers.
