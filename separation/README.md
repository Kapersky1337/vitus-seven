# When did a water-like gap appear?

**Zeel Patel · 26 December 2026 · Vitus Lake, Alaska**

On **18 June 2025**, site B was connected to the north edge of the image through pixels outside our water mask. On **1 July**, a closed ring of water-like pixels surrounded a shape matching B. The three passes in between failed the local quality screen. This 13-day interval brackets a change in the images. It cannot date the birth of an island.

![Equivalent 800 m windows with water-like cells, snow or ice, other pixels and example crossings. The minimum crossing at B grew from zero to one to three classified water cells.](neck.svg)

The pink cells show one way to reconnect B to the north by changing the fewest water labels. On 1 July, **one cell was enough**. It took three on 28 July and four on 17 August. On each of the 12 matching dates in 2026 it took only one or two. The count measures sensitivity to labeling. Diagonal moves, mixed pixels and uncertain shorelines make it unsuitable as a distance in meters.

## What repeated?

The search covered May through October in 2023–2026. The dates below are the first matches **in this sample**, assessed against shapes selected from the 1 September 2026 image. A blank means the sample offers no earlier northern connection by the test below. A missed match can result from snow, ice, clouds, a shift in shape or a classification error.

|Site|Last earlier northern connection|First ring|Rings / usable dates|Stable|Strict|
|---|---|---|---:|---:|---:|
|A|21 Sep 2024|19 May 2025|25 / 47|23|16|
|B|18 Jun 2025|1 Jul 2025|22 / 47|20|4|
|C|21 Jun 2024|12 Aug 2024|30 / 48|30|22|
|D|16 Jun 2024|5 Aug 2024|29 / 42|28|27|
|E|19 Jun 2023|22 Jul 2023|33 / 42|32|22|
|F| |18 May 2023|37 / 41|36|22|
|Tsitus (control)| |18 May 2023|35 / 36|34|31|

B passed the strict test on 28 July, 5 August, 17 August and 22 August 2025. None of the 2026 matches passed that test. D passed most often among A–F after shrinking the water mask. Tsitus, a known island, is much larger than the six targets, so it is a limited control.

**The spectral rule matters.** The Sentinel-2 scene classification layer (SCL) by itself labeled 98.2% of B’s reference area as water on 1 July 2025. Adding a shortwave infrared cutoff excluded much of that area from the water mask. On that date the match scored 0.72–0.78 across the five cutoffs. SCL alone recovered the footprint on 0 of 47 usable B passes, compared with 18 of 48 for C and 35 of 36 for Tsitus. A surface with a different spectrum than nearby water could be sediment, ice, debris-covered ice or a mixture. These tests cannot determine grounding, permanence, earlier exposure or priority of discovery.

[All 294 scenes](screen.csv) · [Site results](summary.csv) · [Individual matches](rings.csv) · [Crossings at B](neck.csv) · [Example changed cells](witness.csv)

## How to check it

1. **Screen locally.** We searched tile 7VCG using the Sentinel-2 L2A collection in Earth Search. The 7.2 × 6 km window starts at 367500 E, 6677400 N in EPSG:32607. It contains 300 rows and 360 columns at the native 20 m resolution of SCL and band 11. Of 294 catalog entries, 51 passed at one or more sites. The screen counts SCL classes 0, 1, 3, 8, 9 and 10 within a 60 × 60 cell square centered on each site's reference position, or 140 × 140 for Tsitus. At most 5% may be flagged. Rows with `clear=0` are excluded from site totals. A pass can still contain shadows, snow, ice or cloud.
2. **Find an enclosed shape.** Our main water mask requires SCL class 6 and stored band 11 value below 450. These empirical thresholds apply to the supplied Earth Search assets. The largest edge-connected body of mask cells must touch the south side and either the east or west side. We group its complement using eight neighbors, reject groups touching any edge, then take the one with greatest overlap in area with each fixed 10 m footprint. These groups may include interior pools. Each 20 m cell covers four 10 m cells. We calculate intersection divided by union on that aligned grid. A ring requires a score of at least 0.50.
3. **Vary the rule.** Stable matches pass at all five band 11 cutoffs of 250, 350, 450, 550 and 650 with SCL 6, and at 450 with SCL classes 2–7 allowed. The columns `after_1` and `after_2` also require a match after shrinking the 450 mask with a 3 × 3 or 5 × 5 square. This can change both the boundary and the overlap score. Strict matches are stable, pass `after_1` and have no flagged or SCL 11 snow or ice cells over the reference. The `class_only` score omits band 11.
4. **Check the northern connection.** The `northern` field is the fraction of the reference connected to the north edge via eight-neighbor paths outside the broadest mask, SCL 2–7 with band 11 below 650. The table requires at least half the reference. On 18 June this fraction was 1.0 at B.
5. **Test a single cell at B.** For each of the 47 usable passes we separately count the fewest water cells on any eight-neighbor path from row 97, column 94 to the north edge, using the full mask at each cutoff with SCL 6. The figure displays the 450 threshold. Two algorithms agree for all 47 at that threshold. Changing only the listed zero-based row and column pairs allows a route with zero water cells.

## Reproduce offline

The tables and graphic use the compact masks included here. The lower four bits of each byte in `wet.npz` hold SCL. The upper four count the band 11 cutoffs at or below the measured value. Run inside this directory in a Python environment with NumPy and SciPy. Tested versions are in [requirements.txt](requirements.txt).

```sh
python audit.py
python neck.py
python trace.py
python figure.py
```

To check the seven reference masks against the [original project archive](../laser/site_b.npz), run `python reference.py`. It also accepts a path to that archive. To rebuild from the saved [catalogue](inventory.json) in a separate working copy, install the remaining requirements and run `python wet.py` before the offline steps. It downloads TIFF ranges and caches clipped windows. Run it again if a request times out. The optional `python inventory.py` refreshes the catalogue from Earth Search, which may change over time.

Contains modified Copernicus Sentinel data (2023–2026) via [Earth Search](https://earth-search.aws.element84.com/v1/) and the [AWS open data registry](https://registry.opendata.aws/sentinel-2-l2a-cogs/). See the [Sentinel-2 processing description](https://sentiwiki.copernicus.eu/web/s2-processing) for scene classification limitations.
