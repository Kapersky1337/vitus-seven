# Does the signal survive before atmospheric correction?

**Zeel Patel · 26 December 2026 · Vitus Lake**

[Surface analysis](../substrate/README.md) · [Top-of-atmosphere measurements](toa.csv) · [Alignment test](alignment.csv) · [Original scene identifiers](scenes.csv)

Yes. At the same 52 cells at C, the median near-infrared contrast in seven Sentinel-2 images from 2026 is higher than in each of the three earlier images, even before Level-2A surface correction. That processing step alone cannot account for the difference.

This is a second processing path for the **same exposures**. The cells were selected using the 2026 surface product. Actual atmospheric differences, sensor geometry, water, moisture, season and selection bias remain possible contributors. This check cannot establish vegetation, buried ice, stable land or a discovery date.

## What changed

The table uses median top-of-atmosphere NDVI, computed for each cell as (near-infrared − red) / (near-infrared + red). The C remainder is the other 176 interior cells. The B and Tsitus columns use their entire reference interiors.

| Date | C, same 52 cells | C remainder | B | Tsitus |
|:--|--:|--:|--:|--:|
| 20 Aug 2024 | −0.002 | −0.052 | −0.074 | 0.517 |
| 8 Jul 2025 | 0.067 | −0.025 | −0.070 | 0.610 |
| 28 Jul 2025 | 0.059 | −0.027 | −0.076 | 0.630 |
| 26 Jul 2026 | 0.264 | 0.031 | −0.076 | 0.671 |
| 27 Aug 2026 | 0.286 | 0.063 | −0.075 | 0.632 |
| 1 Sep 2026 | 0.329 | 0.077 | −0.064 | 0.633 |
| 9 Sep 2026 | 0.314 | 0.044 | −0.083 | 0.584 |
| 11 Sep 2026 | 0.300 | 0.051 | −0.085 | 0.538 |
| 24 Sep 2026 | 0.345 | 0.049 | −0.086 | 0.502 |
| 29 Sep 2026 | 0.353 | 0.063 | −0.086 | 0.484 |

* In the two late-July Sentinel-2B images, the patch median red reflectance falls from 0.1117 to 0.09285 as median near-infrared rises from 0.1271 to 0.15835. The 2025 and 2026 July images use different relative orbits, 057 and 100. Comparing 28 July 2025 and 1 September 2026 keeps the satellite and orbit 057 fixed while changing season.
* Moving the selected cells by zero or one 10 m cell along either grid axis gives nine placements per date. Across them, the highest median in the three earlier scenes is 0.071. The lowest in the seven 2026 scenes is 0.245.
* Even the whole C interior, including the 176 other cells, has a negative median in each earlier scene and a positive median in every 2026 scene. A, B, D, E and F have negative interior medians on all ten dates. Top-of-atmosphere and surface NDVI are different quantities. Their thresholds are not interchangeable.

## Reproduce

Install the [parent requirements](../requirements.txt) and Pillow with JPEG2000 support. From the repository root run the following.

```sh
python3 -m pip install Pillow==13.0.0
python3 atmos/identify.py
python3 atmos/retrieve.py
python3 atmos/compare.py
```

The [Earth Search catalog](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l1c) identifies the matching Level-1C products. The script checks the stated grid, offset and scale. The public Sentinel archive on AWS supplies the original 10 m B04 and B08 JPEG2000 files. The downloader reads headers and two complete JPEG2000 tiles per band, about 37 MB total. Rerun after a connection failure to retry unfinished windows.

Tiles 28 and 29 start at column 6144 and 7168, both at row 2048. Preserve their compressed payloads, drop the optional obsolete tile-length directory and renumber the tiles on a 2048 × 1024 canvas. The original 720 × 600 study window begins at column 6750, row 2262 of the full granule. Convert the 15-bit counts with reflectance = DN × 0.0001 − 0.1. Take all positive red and near-infrared pairs inside the fixed masks. All sites have complete data. No further scene-class filter is applied.

For an optional verification, install the OpenJPEG command-line tools and run `python3 atmos/verify.py`. Direct decoding in the original 10980 × 10980 frame with tile numbers 28 and 29 matched all 8,640,000 study-window samples across the 20 band files. Both decoder paths use OpenJPEG. This checks tile placement and scaling, with no second instrument involved.

Contains modified Copernicus Sentinel data (2024–2026), via [Sentinel-2 on AWS](https://registry.opendata.aws/sentinel-2/) and Element 84 Earth Search.
