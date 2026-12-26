# How much ice would put the bed below the lake?

Zeel Patel · 26 December 2026

Compare historical surface S, historical thickness T and current laser return L at the same horizontal location. Under a fixed bed, B = S − T. If the laser sees lake water and the entire footprint is submerged, then T must exceed S − L. A positive gap B − L is the additional historical thickness needed to reach *zero* water depth at that surface. Any actual depth increases the required thickness. This accounting identity cannot measure depth.

At R38C27 the published bed plus thickness gives 103.970 m against 13.336 m by laser. This requires at least 90.634 m of ice at the historical epoch in the fixed-bed interpretation. The grid supplies 5.420 m. Rounding affects the last millimetre. IceBoost gives 67.222 m on a surface 3.098 m higher. Its paired bed is still 26.510 m above the return. At R36C26, changing the thickness alone reduces the discrepancy by 47.556 m and changing the surface accounts for another 1.481 m. See [results](results.csv), [samples](samples.csv) and [source hashes](sources.csv).

## Matched coverage

Each row counts locations on the 100 m Tober grid. The reference is the largest of the qualifying beam medians in each cell, conservatively taking the smallest residual. A substitution keeps S fixed and changes only T. The final row changes both. Comparisons use the published raster transforms, without shifting to reconstructed nodes. No vertical conversion is needed for thickness. The native paired surfaces use WGS84 ellipsoidal heights.

|Inputs|Available positions|Above laser|Above by >50 m|Above by >50 m on 32 common positions|
|---|---:|---:|---:|---:|
|Released Tober grid|36|12|8|4|
|IceBoost thickness|35|14|0|0|
|Farinotti thickness|32|0|0|0|
|Millan thickness|35|2|1|0|
|IceBoost surface and thickness|35|13|0|0|

These results show sensitivity to the selected input. A deeply negative result can still be wrong. Boundaries, epochs, projected grids and native resolution differ. The methods can share underlying data. The 32 Farinotti samples represent only 24 distinct 200 m pixels. No ranking or statistical independence follows. Do not interpret the hybrid values as published bed maps from the respective teams.

## Repeat

Run `python3 triangulate/check.py` from the repository root for the offline calculation. To rebuild the sampled table, use an empty scratch directory as the working directory and run the absolute script paths in order, `originals.py`, `fetch_models.py`, then `source_grid.py`. Fetching selected archive members requires HTTP byte ranges. The extractor checks ZIP member CRCs. The resampled 50 m Farinotti field in that archive is retained for comparison only. The calculations use the original 200 m grid instead. Sample columns record source row and column. Nonpositive or missing thickness is excluded. The IceBoost uncertainty column is a model output, unused in these substitutions.

Derived from [Tober et al.](https://doi.org/10.25422/azu.data.22223923) (CC BY 4.0, including regridded comparison fields), [Farinotti et al.](https://doi.org/10.3929/ethz-b-000315707), [Millan et al.](https://doi.org/10.1038/s41561-021-00885-z), [Maffezzoli et al.](https://doi.org/10.1038/s41597-026-07744-9) and [NASA ICESat-2](../crossing/). All values in metres. See the [source alignment and reconstruction](../cause/).

The substitutions apply only at the published pixel centres. A half-cell move can change which comparison pixel is sampled, or lose coverage entirely. At the reconstructed R38C27 node both IceBoost and Millan are missing. Do not transfer the native-centre IceBoost result to that node.
