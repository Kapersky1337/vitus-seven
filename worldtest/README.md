# Where a modeled glacier bed sits above the water

**Zeel Patel · exploratory paired-season screen · 26 December 2026**

At Glaciar Viedma in Argentina, the largest discrepancy in this sample is **+227.14 m**. On the model grid, the implied bed is 477.14 m above the geoid. The nominal lake level is 250 m. Two summer satellite scenes classify the entire sampled cell and a surrounding margin as water. Six of eight attempted scene windows in the frozen data support the same cell.

**The strongest evidence concerns the surface height used in the calculation.** At the peak, IceBoost's surface is 487.37 m after geoid subtraction. A different edited elevation product reports 251.00 m at the nearest sample. Keeping the modeled 10.23 m ice thickness and substituting this second surface moves the apparent excess from +227.14 to −9.23 m. This arithmetic isolates sensitivity to the surface choice. It would be physically inappropriate to interpret a later lake surface minus historic ice thickness as a corrected bed.

[All 20 windows](summary.csv) · [6,292 cell records](cells.csv) · [Nine flags](viedma-comparison.csv) · [Eight Viedma scenes](viedma-scenes.csv) · [Inputs and source URLs](sites.json)

## What survives the checks?

| Screen | Cells above reference by more than 50 m |
| --- | ---: |
| Two years of water classifications and SWIR check | 15 |
| Also require the largest connected water body in each year | 11 |
| Also erode that mask by 20 m, the primary test | 9 |
| Replace the 20 m erosion with 100 m | 2 |
| Primary test plus valid positive thickness in a 3 × 3 neighborhood | 3 |
| Require **every** cell of the 3 × 3 neighborhood to pass the primary test | **0 of 3,771** |

The counts in this table use only windows with assigned water levels. The final three rows are separate tests. There were 49 positive residuals, nine above 50 m and six above 100 m. All nine large flags are at Viedma. Across the 13 other windows with usable cells, the largest positive residual was 47.10 m at San Rafael, Chile. Six paired windows had no support and give no information about bed agreement.

The seven eastern flags pass in five to seven of eight scenes. Four of their centers are 15–35 m outside the RGI 6 outline even though 14–35% of their cell areas intersect it. The largest flag lies **inside**, 66 m from the outline. Its entire cell intersects the historic glacier. An overlapping outline alone cannot explain all seven. The seven cells have exactly 251 m at their nearest Copernicus GLO-30 points, with model surface differences of 135–236 m. The other two flags further west pass in only two scenes. Their surface products agree to within 5 m. The two groups need separate investigation.

The [published gridding code](https://github.com/nmaffe/iceboost/blob/c629736f50d3cbe1a8ee787708ab62117a9ab8c2/iceboost_deploy.py#L833-L916) assigns nearest model points to grid cells and clips with `all_touched=True`. Two adjacent eastern flags share exactly the same thickness, uncertainty, surface and geoid values. This is consistent with support extending across a model edge. The distributed files do not identify the exact contributing source points or processing revision. Source elevation edits, epoch differences, displacement onto steep adjacent terrain and ice-thickness errors remain possible.

## Reproduce

From this directory, use Python 3.11 or newer with a current scientific stack.

```sh
python -m pip install -r requirements.txt
python replay.py
python compare.py
```

This offline run regenerates the four linked CSVs. To audit the frozen arrays against their original URLs, use the following commands.

```sh
python acquire.py RGI60-17.05076 --only-selected
python compare.py --online
```

The first command checks all four model bands and both selected water masks plus their masked SWIR data. Omit the flag for all eight Viedma scenes. Use `all` as the ID to check every window. The second command independently reads the original RGI polygon and the nine GLO-30 samples via GDAL. Run without Python optimization so assertions are enabled. Changes to a live product or network failures can prevent matching. The offline files retain the inputs used here.

## Selection and units

1. This is a deliberately chosen convenience sample of glacier termini, with extra acquisition effort at Viedma after first seeing a signal. Of 24 intended targets, 20 had usable paired scenes at the data freeze. The excluded IDs were RGI60-03.01710, 06.00483, 07.01464 and 19.02625. For 14 of the 20, both an assigned reference and at least one qualifying model cell were available. These span Arctic Canada, Svalbard, the Russian Arctic, Patagonia, South Georgia and New Zealand. There is no global prevalence estimate. Cells and acquisitions are spatially or temporally correlated.
2. Each 7 km square was centered near a low model surface. Among cells within 4 m above the valid surface's 0.1st percentile or lower, choose the cell nearest their median row and column. Earth Search Sentinel-2 L2A candidates covered that point in July 1–September 10 in the north and January 1–March 25 in the south in 2025 and 2026. The search favored low scene cloud. Retrieval failures, swath gaps and incomplete coverage limit the sample. The manifest freezes 69 scene windows, including repeat scenes across sites. They are the denominator for scene selection here.
3. The model has 100 m cells. For each cell, sample the covering Sentinel-2 pixel at 25 equally spaced 20 m subcell centers. Require SCL class 6 and a stored B11 value below 450. This is an empirical **raw digital number** gate. Processing offsets differ across assets, so avoid interpreting it as a calibrated reflectance cut. Thresholds 250 and 650 give seven and nine large flags respectively on the selected dates. Use each scene's largest four-connected component of at least 250 subpixels and erode one pixel with a square filter. For each year use the scene with most remaining water in the whole window, breaking ties by manifest order. Require all 25 subpixels in **both** selected scenes. Water labels can include shadow and turbid ice. Connectivity within a window cannot prove hydraulic connection to the reference lake or ocean.
4. Valid model cells have finite height and geoid and thickness strictly between 0 and 10,000 m. Compute `excess = h_wgs84 − n_geoid − thickness − reference` in meters. IceBoost stores TanDEM-X Edited DEM v1 ellipsoid height and EIGEN-6C4 geoid height. Nominal marine level is 0 m. Nominal lake references are [Viedma 250 m](https://www.scielo.cl/scielo.php?pid=S0718-71062022000200169&script=sci_arttext), [Argentino 185 m](https://www.cambridge.org/core/journals/annals-of-glaciology/article/contrasting-glacier-variations-of-glaciar-perito-moreno-and-glaciar-ameghino-southern-patagonia-icefield/E51929DAD762A60545B0888B07E3BE34) and [Tasman 717 m](https://www.erdkunde.uni-bonn.de/article/download/2650/2639/2653#page=2). These are literature values, without a contemporaneous tide, gauge or local vertical-datum transformation. Raising the Viedma reference by 10 m leaves eight large flags. The 50 m cut is an exploratory magnitude threshold. The reported IceBoost uncertainty concerns ice thickness alone.
5. The comparison uses the nearest GLO-30 point at each flagged center. GLO-30 uses EGM2008, with [water flattening and shoreline editing](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM). Both surface products draw on TanDEM-X, so they share source observations. This is an editing and support comparison with residual geoid and epoch differences. Neither product supplies surveyed bathymetry. A negative result also cannot validate bed depth.

## Files and credits

- `tiles/*.npz` uses zero-based indexing. Arrays `t,e,w,n` are thickness, reported thickness uncertainty, ellipsoid height and geoid. `q` is the SCL water indicator and `s` contains stored B11 only where that indicator is true. `cfg` holds EPSG, upper-left grid corner easting and northing, and grid size. Native row and column numbers in CSVs refer to the original model. Dates ending in 99 in the inventory indicate unresolved date fields. `viedma-source.json` stores the historic outline in EPSG:3857 and GLO-30 values keyed by source row and column. [Source tile](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S50_00_W074_00_DEM/Copernicus_DSM_COG_10_S50_00_W074_00_DEM.tif).
- Niccolò Maffezzoli et al., [Ice thickness of the world's glaciers](https://doi.org/10.5281/zenodo.17724512), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cropped from the [IceBoost viewer](https://nmaffe.github.io/iceboost_webapp/) RGI62 per-glacier products, TIFF tag **ICEBOOST v2.0 model**, produced 5–7 November 2025. This release preserves four bands and derives cell residuals.
- RGI Consortium (2017), [Randolph Glacier Inventory 6.0](https://doi.org/10.7265/N5-RGI-60). Selected attributes and a single Viedma polygon from [GLIMS](https://www.glims.org/).
- Contains modified Copernicus Sentinel data (2025, 2026) made available via [Earth Search](https://earth-search.aws.element84.com/v1) and the Sentinel-2 COG public archive.
- GLO-30 comparison produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Source data retain their respective licenses. These checks are reproducible research, without independent human review or field confirmation.
