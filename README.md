# Half a kilometre down

**Zeel Patel · 27 December 2026** · [Explore Patagonia](https://kapersky1337.github.io/vitus-seven/deep.html) · [Versión en español](https://kapersky1337.github.io/vitus-seven/profundidad.html) · [Methods, data and credits](atlas/) · [Watch 27 seconds](https://kapersky1337.github.io/vitus-seven/atlas/depth.mp4)

Across two lake sectors in Argentine Patagonia, 11,316 sonar readings fall within 475 matched 100 m squares. Median measured depth reaches 500 m in 121 squares. Depths inferred from two glacier reconstructions reach it in zero. [Follow 978 consecutive readings at Brazo Upsala](https://kapersky1337.github.io/vitus-seven/deep.html#readings) or [check the 475 comparisons](atlas/comparison.csv).

[Could changing the surface height fix it?](https://kapersky1337.github.io/vitus-seven/deep.html#geometry) Even setting the historical ice surface at survey lake level, median water depth exceeds both ice thickness estimates in 302 of 475 cells. Adding a third product leaves 218 of 472. The [geometric test](othermodel/GEOMETRY.md) assumes a common bed, position and grounded ice.

The field teams had already documented this deep water. This comparison tests a particular use of historical ice data. The calculations are reproducible, the geographic sample is limited, and external scientific review is pending. The [atlas](atlas/) explains source attribution and noncommercial share-alike terms.

## Seven in the melt

**Alaska study** · [The lake below the bed](https://kapersky1337.github.io/vitus-seven/bed.html) · [Methods and limitations](STUDY.md) · [Download the research note](bed-study.pdf)

**Zeel Patel · 26 December 2026 · Exploratory satellite measurements**

[Open the interactive sequence](https://kapersky1337.github.io/vitus-seven/) · [Candidate ledger](all-candidates.csv) · [Every match](checks.csv) · [Parameter sweep](sensitivity.csv)

In one 7.2 by 6 km window of Vitus Lake at Alaska’s Bering Glacier, seven island-like footprints recur across four selected Sentinel-2 dates. Tsitus is well known. The other six measure 26.96 ha together on the reference grid. A single image gives 24 apparent candidates of at least a hectare. Choosing by appearance alone is risky in a calving lake.

The area had already come up in an earlier exploratory survey for glacier-associated islands. This test remeasures a rectangle without seeding individual locations or hand-drawing boundaries. Region, thresholds and clear inspection dates were selected with knowledge of the images. The extra dates are sensitivity checks. This is an exploratory case study, with no estimate of completeness, no assertion of first discovery and no field confirmation of the nature of the substrate.

## A bed above the measured surface?

A local check against two NASA laser passes raises a problem with using a published bed model to infer land at this retreating margin. Eight of 36 model cells passing an exploratory water and laser screen put the bed over 50 m higher than the measured surface. In the example south of B, the estimates are 83.03 m for the bed and 13.37 m for the surface. This is a comparison between a modeled bed and later measurements, with unresolved timing, boundary and registration questions. It does not quantify erosion or regional model error. [Full check](crossing/README.md) · [Radar lines and model](radar/README.md) · [Reporting notes](REPORTING.md)

## Which shapes merit a closer look?

[Compare map editions](prior/README.md) · [294-scene separation test](separation/README.md) · [Control for apparent movement](motion/README.md) · [Infrared signal at C](substrate/README.md) · [Before atmospheric correction](atmos/README.md)

[Google Earth KML](vitus.kml) · [GeoJSON](vitus.geojson) · [All coordinates](separation/points.csv). These are optical grid outlines. For comparison in a GIS, not navigation. With the root requirements and shapely 2.2.0, run `python3 exchange.py` at the repository root. It cross-checks the tables and rebuilds the polygons from the archived masks.

## How high is the surface?

[The ICESat-2 profile at B](https://kapersky1337.github.io/vitus-seven/#laser) adds a vertical measurement on 13 August 2026. Five estimates of the interior median, using different optical outlines of the same feature and one laser pass, range from 1.91 to 1.97 m above nearby water. The whole-mask result is much more sensitive. A grazing track at C is inconclusive. These data cannot identify the substrate. [See the photon data, sources and analysis](laser/README.md).

## A slope before the lake

[Compare the cross sections](https://kapersky1337.github.io/vitus-seven/#history). At four fixed positions from the 2026 track, the north end stood 20.90 to 24.28 m above the south end on seven usable stereo strips from 2016–19. The two laser endpoints now read just 0.11 m apart in elevation. There is a rise between them. [Source heights, quality flags and limitations](history/README.md). DEM(s) courtesy of the Polar Geospatial Center.

## How to check

Use Python 3.14 with the packages listed in [requirements.txt](requirements.txt). Starting from the project root, run the following.

```sh
python3 -m pip install -r requirements.txt
python3 fetch.py
python3 measure.py
```

The [scene manifest](scenes.json) contains 16 Sentinel-2 Level-2A scenes and three Landsat Collection 2 Level-2 scenes. The fetcher uses public byte ranges on the specified single-band DEFLATE GeoTIFFs. Microsoft issues a temporary read token for its public Landsat collection at run time. No account keys are required. Raw clips are cached in tiles and can be removed after the run. The site is static. Open index.html with its frames folder beside it. Recomputing the CSVs does not rebuild the web interface.

* Grid EPSG 32607, west 367500, north 6677400 metres. Nearest-neighbour registration, native Sentinel-2 10 m visible and NIR, 20 m SWIR and classification resampled onto 10 m cells. Landsat stays on a separate aligned 30 m grid. A 10 m cell contributes 0.01 ha of projected area. Rounding to a cell does not imply survey precision.
* Operate on the stored digital numbers in the named assets. Candidate water has B11 below 450, B03 at least 400, B08 below B03 and scene class 2 through 7, inclusive. Shadows and sediment can still fool this rule. The published frames plot B04, B03, B02 divided by 3700, clamped to one and raised to 0.68 on all Sentinel dates. Some assets carry different offset metadata. This display is not calibrated for comparing physical brightness over time. No labels are embedded in the frames.
* Find all eight-connected components of the complement. Discard components that reach any edge of the rectangle. On 1 September 2026 retain footprints of 100 cells or more. In each comparison image take the closed patch with greatest shared area, then divide intersection by union. Require at least 0.50 in all three comparison images, 9 September 2026, 28 July 2025 and 8 July 2025. Rings mark reference centers and are not boundaries. A zero means no closed overlap. The earlier images test the same fixed shapes retrospectively, so a miss cannot date a separation. One later scene, 24 September 2026, also misses two sites.
* Vary the SWIR threshold, square erosion radius of water and overlap requirement. This is 75 combinations. At 450, one-pixel water erosion and 0.50 overlap, six pass. The SCL-only comparator classifies only pixels with class 6 as water. Some small dark sites are themselves classified as water.
* Landsat 8 on 27 July 2025 and 28 July 2026 and Landsat 9 on 30 August 2026 test spatial persistence on different instruments. Compare each reference at the centers of 30 m pixels to blobs surrounded by valid non-fill SWIR1 digital numbers below 8200. All 21 site-date matches exceed 0.68 overlap. This deliberately simple shape test ignores cloud and shadow flags. Adding the NIR versus green comparison and rejecting pixels with any of the six lowest QA bits set gives only 3, 4 and 1 matches respectively at 0.50. Do not infer water chemistry, channel depth or continuous open water. See [USGS water limitations](https://www.usgs.gov/faqs/why-are-negative-values-observed-over-water-some-landsat-surface-reflectance-products) and [QA bits](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands).

## Context and credits

The [USGS account of Bering Glacier](https://pubs.usgs.gov/pp/p1386k/pdf/06_1386K_chugach.pdf) describes ice overtaking the north end of Tsitus in the 1990s. [Prior USGS lake research](https://pubs.usgs.gov/of/1993/0266/report.pdf) describes small unnamed islands in Vitus Lake. A local history, older map, oblique flight photograph or ice-core observation could materially change the interpretation.

Contains modified Copernicus Sentinel data (2018–2026), via [Earth Search](https://earth-search.aws.element84.com/v1/). Landsat imagery courtesy of the U.S. Geological Survey, via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2). The code performs the measurements. AI tools assisted coding and image inspection. No navigation use.
