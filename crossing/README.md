# When the predicted bed sits above the measured surface

Zeel Patel · Vitus Lake, Alaska · 26 December 2026

An exploratory check of a changing glacier margin, open for independent review. The narrow question is whether one can use the released bed estimate to identify islands here. **The estimate fails a physical consistency check in part of this window.** If interpreted as a present bed under lake water, it must be below the water surface. This is a test of a local application. It cannot diagnose the cause, validate the surface as land, or evaluate regional ice volume.

![Laser segment estimates and the model grid at the same positions](profile.svg)

## Two clear examples

|Date, beam|WGS84 centre of 100 m grid cell|Water pixel centres|Model mean ± model 2σ|ATL03 laser median|Model minus laser|
|---|---|---:|---:|---:|---:|
|16 Jul 2025, gt1l|60.187759, −143.345556|100/100|92.291 ± 2.531 m|12.913 m|79.378 m|
|13 Aug 2026, gt2r|60.192147, −143.355117|99/99|83.028 ± 2.263 m|13.373 m|69.655 m|

These use the two original [short photon extracts](../laser/README.md) near C and south of B, respectively. The second cell contains 1,725 high-confidence returns in that extract. The middle 80% span 13.219–13.511 m. Every optical pixel centre inside that 100 m cell passed the water rule on all five dates. At every position in the surrounding 5 × 5 model cells, the mean minus twice the reported model standard deviation exceeds 43 m. The 2025 example sits at the edge of the grid and lacks that robustness check. Two-sigma here describes the supplied model under its assumptions. It does not bound errors in the inputs, the geographic registration or the boundary conditions.

## A wider test

After seeing the discrepancy, I expanded both passes to the same bounding box, 143.375–143.278° W and 60.186–60.204° N. I included all four beams returning photons for each pass, tracks 464 and 929. The larger window includes the original measurements. It samples 1,919 returns in the highlighted cell, for a median of 13.370 m. [All beam and cell results](wider.csv) include rejected rows and missing grid values.

A record compares one beam on one date to one cell. Require at least 100 high-confidence photons, a 10th-to-90th percentile range of at most 0.5 m, a finite model mean, and at least 90 optical pixel centres in the cell, all water-like across all five masks. **41 records representing 36 distinct cells pass.** The model exceeds the surface on 13 records. In nine records across eight distinct cells it exceeds it by over 50 m. Six of the eight are on two neighbouring beams in August 2026. Both beams show the same trend. The screened surface medians range from 12.91 to 13.50 m. This is a local, post hoc check. Neither the returns, nearby cells nor paired beams are independent trials. There is no estimate of error prevalence outside this window.

## Check the assumptions

1. Use high-confidence [NASA ICESat-2 ATL03](https://nsidc.org/data/atl03) heights, as returned by OpenAltimetry, on the WGS84 ellipsoid. Each file contains the source URL. The [ATL08 segment comparison](segments.csv) comes from the same underlying pass, and is not counted as another independent measurement. Segment heights summarize a neighbourhood around each centre. The plot connects them only to guide the eye. The first two plotted centres are 200 m apart.
2. Transform longitudes and latitudes to Alaska Albers (EPSG:3338), then use the native 100 m cells of the [Tober et al. data release](https://doi.org/10.25422/azu.data.22223923). Sample the grid as released. No vertical shift was applied. The [source paper](https://doi.org/10.1029/2025JF008742) and the COP30 conversion notes refer to ellipsoidal heights. The difference between an orthometric and an ellipsoidal height is about 12 m here, far smaller than the highlighted discrepancy. The [PROJ EGM2008 grid](https://cdn.proj.org/) provides an independent scale check.
3. Assign each 10 m grid centre in UTM 7N to the corresponding Albers cell. The grids are rotated relative to one another. The optical dates are 8 and 28 July 2025, 26 July, 27 August and 1 September 2026. Timing, debris, standing water on ice, floating ice and changing conditions matter. The masks do not measure depth. Elevation agreement in the laser data does not guarantee an unbroken open lake.
4. The bed estimate interpolates between radar observations and uses a glacier outline and surface elevations to help constrain the edge. An older outline over thick ice, differences in the geometry or timing of the inputs, and grid registration all merit checking. The products describe different times. **The gap is neither an observed change in bed height nor a radar measurement error.** The local grid cannot be used to infer that land emerges above this lake without first resolving this discrepancy. See the [radar point audit](../radar/README.md).

## Reproduce

From the repository root run the following with the root requirements installed.

```sh
python3 crossing/compare.py
python3 crossing/figure.py
```

The short passes are in [crossings.csv](crossings.csv). To refresh the longer photon windows, run [beams.py](beams.py) in a clean directory without the eight dated NPZ files. For a separate check, use [the original passes](../laser/README.md) and [the unresampled two-band grid](../radar/bed-window.tif). Each NPZ contains numeric values and a source URL. Blank neighbourhood fields mean that at least one model neighbour was missing.

Credit for the bed grid and model values belongs to Tober, Christoffersen, Holt, Truffer and Larsen (2026), University of Arizona Research Data Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The grid is cropped. Tables and figure are derived comparisons. Laser data courtesy of NASA ICESat-2 via OpenAltimetry. Contains modified Copernicus Sentinel data (2025–2026).
