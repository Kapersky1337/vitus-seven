# How high was the surface before the laser crossing?

Zeel Patel · 26 December 2026

Seven usable ArcticDEM stereo strips place the surface at the modern B centroid between **86 and 92 m in late 2016**, near **74 m in January 2018** and near **53 m in November 2019**. These are heights above the WGS84 ellipsoid. The center was chosen from the later satellite outline, so the observations track a fixed location through time. They cannot establish that a physical feature at that location persisted.

The last available strip also shows a pronounced slope across the four [August 2026 ICESat-2 positions](https://kapersky1337.github.io/vitus-seven/#laser). All four stereo pixels and all 121 cells in each local patch passed the filters.

| ATL08 profile row | ArcticDEM, November 2019 (m) | ATL08, August 2026 (m) |
|---|---:|---:|
| 9 | 63.72 | 13.42 |
| 10 | 58.625 | 15.28 |
| 11 | 46.88 | 15.31 |
| 12 | 42.04 | 13.31 |

A formerly much higher surface is consistent with ice loss at the glacier margin. The data cannot tell whether the present raised surface is sediment, ice or a mixture. The strongest modern comparison uses the two higher returns relative to neighboring lake returns **on the same laser pass**.

## Comparing shape across instruments

[Replay all seven dates](https://kapersky1337.github.io/vitus-seven/#history) · [Plotted heights](relief.csv) · [Laser estimates](../laser/profile.csv)

For each acquisition subtract the southern endpoint from all four elevations. A constant vertical offset cancels. The earlier north-minus-south differences range from 20.899 to 24.282 m over about 300 m. Substituting the median in each 22 m square gives 21.883 to 24.062 m. The two endpoints in the 2026 ATL08 product differ by 0.113 m. Its two central segments sit nearly 2 m above that southern reference. The digits report arithmetic on the extracts, without implying centimetre accuracy.

This comparison uses only dates where the four sampled cells and all four 11 × 11 patches pass the flags. It does not remove tilt, horizontal registration errors, ice motion, seasonal change or mismatched sampling footprints. There are no measurements here of the intervening profile between November 2019 and August 2026. Run `python3 relief.py` here to regenerate the table directly from the two archived CSVs.

## Archive selection and uncertainty

We inspected all nine [public 2 m ArcticDEM v4.1 strips intersecting a small box at the centroid](https://stac.pgc.umn.edu/api/v1/search?collections=arcticdem-strips-s2s041-2m&bbox=-143.35568%2C60.19481%2C-143.35567%2C60.19483&datetime=2016-08-01T00%3A00%3A00Z%2F2019-12-31T23%3A59%3A59Z&limit=100) from August 2016 through December 2019. The start limits the comparison to the previous decade. Dates come from the catalog UTC datetime. The last observation is 9 November UTC, with 8 November in the strip identifier.

Why stop in 2019? On 26 December 2026 [four follow-up searches](coverage.csv) found zero entries from 1 January 2020 through 00:00 UTC on 26 December 2026 in the public Polar Geospatial Center ArcticDEM s2s041/s2s042 and EarthDEM s2s041 strip catalogs. We checked the centroid box and the wider rectangle from −143.359 to −143.352 longitude, 60.192 to 60.198 latitude. Later images may exist elsewhere. The [PGC access guide](https://www.pgc.umn.edu/guides/stereo-derived-elevation-models/pgc-dem-products-arcticdem-rema-and-earthdem/) describes restrictions on Alaska data from June 2022. This analysis only uses publicly released 2016–19 products.

The fixed coordinates are in WGS84 longitude and latitude (EPSG 4326), transformed into Arctic polar stereographic coordinates (EPSG 3413). Each row of [historical.csv](historical.csv) uses the containing raster pixel. Acceptance requires a zero quality mask, a direct stereo match (matchtag 1) and a finite, non-nodata height. The December 2016 and December 2018 centroid samples carry a water flag, so their center heights are blank. Each 22 × 22 m neighborhood provides a count of valid cells and their 10th, median and 90th percentiles. These summarize local relief, without estimating registration error.

PGC supplies [unregistered strip elevations](https://www.pgc.umn.edu/data/arcticdem/). Separate acquisitions may have different horizontal and vertical biases. The 2026 ATL08 segment estimates span a much larger area than an individual DEM cell. We have not tied the surveys to shared ground control, corrected for seasonal snow or shown that stereo matching resolved the same physical surface. These limitations preclude a precise thinning rate. Ellipsoidal heights must also be distinguished from elevations relative to a geoid or sea level.

## Reproduce

Run the two standalone checks using Python with requests, numpy, rasterio and pyproj. Tested versions were 2.34.2, 2.5.5, 1.5.2 and 3.8.0 respectively. The historical check uses GDAL HTTPS byte-range reads of public cloud-optimized GeoTIFFs. It reads three layers per strip without saving raster files. The coverage check only requests metadata. The catalogs can change.

```sh
python3 history.py
python3 coverage.py
```

## Acknowledgments

DEMs provided by the Polar Geospatial Center under NSF-OPP awards 1043681, 1559691, 1542736, 1810976, and 2129685. Geospatial services and access were supported by the same center through NSF-OPP awards 1043681, 1559691, 2129685 and 2434541. [PGC acknowledgment policy](https://www.pgc.umn.edu/guides/user-services/acknowledgement-policy/).

Claire Porter, Ian Howat, Myoung-Jon Noh, Erik Husby, Samuel Khuvis, Evan Danish, Karen Tomko, Judith Gardiner, Adelaide Negrete, Bidhyananda Yadav, James Klassen, Cole Kelleher, Michael Cloutier, Jesse Bakker, Jeremy Enos, Galen Arnold, Greg Bauer and Paul Morin (2022), [ArcticDEM – Strips, Version 4.1](https://doi.org/10.7910/DVN/C98DVS), Harvard Dataverse, V1.4. Accessed 26 December 2026. Tabulated point samples and neighborhood statistics derived from the public PGC products under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Contemporary laser measurements are from NASA ICESat-2 via OpenAltimetry.
