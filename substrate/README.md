# The patch that changes at C

**Zeel Patel · 26 December 2026 · Exploratory satellite measurements at Vitus Lake**

[Main study](../README.md) · [Sentinel-2 measurements](optical.csv) · [Grid cells](interior-c.csv) · [Landsat measurements](thermal.csv)

At C, 52 connected grid cells show unusually high near-infrared contrast on every one of seven selected Sentinel-2 dates from 26 July through 29 September 2026. The same cells had much weaker contrast on the three earlier images in this test. No usable cell inside A, B, D, E or F crosses the same threshold on any of these ten dates.

![Ten maps of the same 228 interior cells at C. The count above 0.30 rises from zero in the first three images to 63–97 in the remaining seven.](signal.svg)

The contrast is consistent with a surface containing vegetation. What supports that surface remains unknown. [USGS explicitly lists Bering Glacier among glaciers where vegetation grows on debris over stagnant ice](https://pubs.usgs.gov/pp/p1386k/pdf/04_1386K_coastmts.pdf#page=3). Even a photograph of plants here would leave buried ice as a possibility.

## What changed

[NDVI](https://www.usgs.gov/landsat-missions/landsat-normalized-difference-vegetation-index) compares near-infrared and red reflectance. It equals their difference divided by their sum. The index often rises with green vegetation. Wet sediment, algae, changing illumination, mixed pixels and atmospheric correction can complicate that interpretation. The 0.30 cutoff is an exploratory contrast test, with no local calibration to plant cover.

| Date | C cells above 0.30 out of 228 | Median in the same 52 cells | Median across Tsitus interior |
|:--|--:|--:|--:|
| 20 Aug 2024 | 0 | 0.091 | 0.709 |
| 8 Jul 2025 | 0 | 0.166 | 0.768 |
| 28 Jul 2025 | 0 | 0.142 | 0.796 |
| 26 Jul 2026 | 63 | 0.388 | 0.841 |
| 27 Aug 2026 | 83 | 0.425 | 0.834 |
| 1 Sep 2026 | 89 | 0.465 | 0.836 |
| 9 Sep 2026 | 86 | 0.469 | 0.799 |
| 11 Sep 2026 | 90 | 0.459 | 0.764 |
| 24 Sep 2026 | 92 | 0.509 | 0.745 |
| 29 Sep 2026 | 97 | 0.535 | 0.742 |

C is centered near 60.188396° N, 143.348376° W. The 52 cells were selected for exceeding the cutoff on **all seven 2026 images**. That selection raises their 2026 medians by construction. The whole-interior counts provide a less selective check. The 52 cells occupy 0.52 ha of the grid. This does not measure the area of plants. Neither pixels nor dates are independent replicates. The sparse earlier dates do not establish when a change occurred.

* [Threshold check](repeat-c.csv). At C, 86 cells exceed 0.20 on all seven dates. At 0.40 the count falls to 17, of which 16 form one connected group. At 0.50 none remain.
* [Boundary and classification checks](buffers.csv). Increasing square erosion from two to five 10 m steps leaves 28 of the original 52 cells. All 52 qualify when restricted to class 4 (vegetation), 5 (non-vegetated) or 7 (unclassified). **None** qualify if unclassified is excluded on every date. On 29 September, 20 of the 52 are labeled vegetation. The [Sentinel scene classifier](https://sentiwiki.copernicus.eu/web/s2-processing) operates at coarser resolution and is not field evidence.
* [Spectral check](spectra.csv). Select the ten complete 20 m blocks at C in which all four interior 10 m cells exceeded 0.30 on 26 July 2026. On 1 September these same blocks show median red reflectance of 0.067 followed by 0.102, 0.159 and 0.168 in successive red-edge bands, then 0.183 in narrow near-infrared. Site B stays near 0.09–0.10 across those bands. The file includes the full interiors, labeled A–F and Tsitus, and the ten selected blocks, labeled C_focus. These extra bands come from the same sensor family.
* [Landsat check](thermal.csv). At C the median NDVI within 50 m of the center exceeds 0.50 on 28 July and 22 September 2026. But even 17 June 2025 gives 0.49, differing from the July 2025 Sentinel observations. The Landsat pixels on all three dates carry high aerosol estimates. Zero pixels at C across the 17 dates pass the stricter aerosol test. This fails as independent confirmation. See [USGS known issues](https://www.usgs.gov/landsat-missions/landsat-collection-2-known-issues).

## What the thermal record says about B

At B, near 60.194820° N, 143.355676° W, Landsat detects a local thermal radiance maximum close to the same coordinates on several passes. These three examples have the strongest positive contrast with at least six center samples passing the cloud screen. The [complete table](thermal.csv) includes weak, reversed and flagged cases and separate Tsitus, lake and glacier comparison points.

| Landsat 8 date | Center samples passing / available | Center median | Surround median | Distance to local peak |
|:--|--:|--:|--:|--:|
| 25 May 2026 | 6/8 | 8.009 | 6.529 | 26 m |
| 3 Jun 2026 | 7/9 | 8.014 | 6.632 | 20 m |
| 28 Jul 2026 | 7/8 | 7.750 | 6.579 | 26 m |

Radiance is in W m⁻² sr⁻¹ μm⁻¹. The medians use only samples passing the cloud screen. The peak search admits flagged pixels and is descriptive. Landsat thermal data have roughly 100 m native resolution and are delivered on a 30 m grid. Distances under 100 m do not locate a precise heat source. On these dates the median distance to a cloud flag at B is just 30–40 m and the surface temperature uncertainty estimate is about 5.7–5.8 K. On 11 August 2025 and 20 June 2026 all nine centers pass the screen yet there is almost no contrast. Dark debris can warm in sunlight over ice. This test cannot distinguish the material beneath it.

## How to challenge the interpretation

1. Compare surveyed elevations against simultaneous lake levels. Motion with the lake or displacement against fixed shore marks would challenge a fixed, grounded surface. A stationary object could still be grounded ice.
2. Check repeated high-resolution stereo models against stable terrain. Persistent local lowering, collapse or a retreating margin would favor buried ice or erosion. A water connection visible at higher resolution could also change the mapped boundaries.
3. A georeferenced close view could separate plants from algae, bare sediment and shadow. Qualified field teams could test for massive ice below debris using radar and direct stratigraphy at multiple positions. No such observations are included here.

## Reproduce

From the repository root, install [the listed packages](../requirements.txt), then run the following. The fetchers read public archives and cache cropped windows in a local tiles folder. Retry unchanged after connection failures.

```sh
python3 substrate/retrieve.py
python3 substrate/opticalfetch.py
python3 substrate/rededge.py
python3 substrate/thermal.py
python3 substrate/optical.py
python3 substrate/spectrum.py
python3 substrate/figure.py
```

**Sentinel-2.** The [ten scenes](metadata.csv) are the 2024–26 subset of the [parent manifest](../scenes.json). Rebuild the seven 1 September 2026 masks from the [stored water mask](../laser/site_b.npz), check every area and the B outline, then erode twice by a 3 × 3 square. Grid centers in EPSG:32607 have easting 367505 + 10x and northing 6677395 − 10y in meters. Use positive 10 m B08 and B04 and nearest-neighbor class codes 2–7 for the base screen. Earth Search reports the processing offset already applied. Reflectance is DN × 0.0001. The 20 m comparison uses mean B04 over each 2 × 2 block, then the native B05, B06, B07, B8A and B11 values. Require all four cells and positive values in the five coarser bands.

**Landsat 8/9.** The [17 dates](thermal-scenes.csv) comprise selected May–September 2024–26 Tier 1 Collection 2 Level-2 scenes with at most 20% scene cloud plus the parent study's 30 August 2026 image at 20.17%. Transform native grid centers to EPSG:32607. Within 50 m of each site use non-fill positive radiance and temperature records with nonnegative cloud distance and temperature uncertainty. The surrounding annulus spans 300 to under 450 m and may mix ice, water and other surfaces. Find peak radiance within 300 m and report median distance on ties. Apply [USGS scaling](https://www.usgs.gov/landsat-missions/landsat-collection-2-surface-temperature) and [quality flags](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands). ST_TRAD scales by 0.001, ST_B10 by 0.00341802 plus 149 K. ST_QA and ST_CDIST scale by 0.01. Clear rows exclude QA_PIXEL bits 0–4. The optical check also excludes bit 5, nonzero QA_RADSAT and B4 or B5 reflectance outside (0,1] after scaling by 0.0000275 and subtracting 0.2. The strict check additionally requires valid, non-fill, non-interpolated and below-high aerosol retrievals. Blank cells indicate no qualifying measurement.

Contains modified Copernicus Sentinel data (2024–2026), via [Earth Search](https://earth-search.aws.element84.com/v1/). Landsat 8 and 9 data courtesy of the U.S. Geological Survey via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2).
