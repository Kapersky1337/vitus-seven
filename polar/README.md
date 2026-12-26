# A 302 m change on the grid, 21 m by ship

**Zeel Patel · Southern Greenland · 26 December 2026**

A fjord floor appears to deepen by **302.3 m** between two grid cells 2.36 km apart. A ship's echosounder measured a change of **21 m** in summer 2022 and **21.5 m** in summer 2024. A constant vertical offset, even one that differs between summers, cannot explain this pattern. The issue here is the shape of the profile.

![Depths at six cells measured by the ship in both summers](profile.svg)

This is an exploratory comparison with [the Alaska investigation](../README.md). It tests whether a grid discrepancy can persist in an area repeatedly crossed by a ship. The selected cells have direct depth records. There is no inference about ice grounding, a newly exposed seabed, glacier retreat, an island or a shared cause with Alaska.

**Prior work matters.** [Dachauer and colleagues (2026)](https://doi.org/10.1017/jog.2026.10172) already used [Sebastian Rosier's survey](https://doi.org/10.5281/zenodo.15432859) to revise a BedMachine v5 profile in the fjord and reported the lack of a shallow sill along the approach to Eqalorutsit Kangilliit Sermiat. See their Figure 12. The glacier has a long record of advance. This check quantifies the mismatch in NOAA's derived global grid and tests how sensitive it is to site selection. The literature and this check share ship data.

## The test

The comparison uses NOAA's ETOPO 2022 **bed** layer and 34,899 depth records from the *Adolf Jensen* across southern Greenland fjords. All 679 occupied 15 arc-second cells, including their 7 × 7 neighborhoods, carry source ID 12, BedMachine. NOAA transformed Greenland version 5 from EIGEN-6C4 to EGM2008 and gridded it in WGS84 geographic coordinates. Results apply to this specific ETOPO grid. Native BedMachine and its uncertainty field were outside the test.

1. Take the survey's projected x and y in EPSG:3413, convert to longitude and latitude, and assign each sounding to its containing N75W060 cell. Row and column start at zero in the northwest. Row is floor of 240 × (75 − latitude) and column is floor of 240 × (60 + longitude). The 2022 and 2023 records were logged manually, the 2024 records automatically. Multiple pings along one track are correlated.
2. For every occupied cell, count the 20 m Sentinel-2 pixel centres inside it on each of three selected dates. Count class 6 as water. Retain ice, cloud, shadow and every other class in the denominator. The main screen requires ≥90% water on **each** date. This is a check for mixed shore or ice cells. It does not certify open water at sounding time.
3. For each cell, compare its entire range of depth records with the range of grid values in a surrounding square. The signed gap is zero if these intervals overlap, positive if all grid values are shallower, negative if all are deeper. The outer cells need not themselves pass the water screen. This deliberately gives the comparison more chances to find agreement.
4. Of 439 cells passing the water screen, 27 have observations in multiple summers. One of those 27 still has a positive gap over 150 m with a 5 × 5 square. This defines the starting cell. Of the 27, 22 have both 2022 and 2024 data. Plot all six within 2.5 km of the start, in order of geodesic distance between cell centres. The line connects sampled cells. It does not trace the ship's course or a continuous channel.

The region, starting cell, thresholds and 2.5 km radius were selected during exploration. [All 679 cells](cells.csv), [year-specific depths](annual.csv), [all 22 paired locations](contrast.csv) and [alternative thresholds](filters.csv) are included so the selection can be challenged. These counts describe one survey's coverage.

## The two ends

| Zero-based cell | Grid depth | 2022 median (records) | 2024 median (records) |
|---|---:|---:|---:|
| R3298 C3392 | 83.684 m | 397 m (1) | 396 m (31) |
| R3303 C3390 | 386.030 m | 418 m (1) | 417.5 m (4) |
| Difference | 302.346 m | 21 m | 21.5 m |

Subtract the first depth from the last independently within each column. Subtract the two ship changes in turn from the grid change. That leaves **281.35 m in 2022 and 280.85 m in 2024**. Using just the closest 2022–24 pair of ship positions within each cell instead of the medians leaves 281.35 m and 279.35 m. The closest pairs are still 58 m and 177 m apart at the two ends.

Allowing either endpoint to take **any** grid value in its own 3 × 3 neighborhood, and any available sounding in its original cell for that year, leaves at least 227.6 m and 222.6 m of excess deepening. Expanding **both** neighborhoods to 5 × 5 removes that positive lower bound. The two-end result depends on spatial alignment.

![Depth ranges near the first cell](depth.svg)

At the first cell alone, centred at 61.25625° N, 45.86458° W, the model is shallower by 312.3 m against the combined ship median. A gap of at least 205.2 m survives a 5 × 5 search and 84.5 m survives 7 × 7. That is a different test from moving both ends. Ship depths are relative to local sea level, corrected for draft but without tidal adjustment. ETOPO's reference is EGM2008. The absolute comparison retains that uncertainty.

## What changes the answer?

| Minimum water on each date | Occupied cells | Grid bed above zero | Multi-year cells | Multi-year cells with 5 × 5 gap >150 m |
|---|---:|---:|---:|---:|
| None | 679 | 5 | 100 | 10 |
| 80% | 497 | 1 | 40 | 1 |
| 90% | 439 | 0 | 27 | 1 |
| 95% | 373 | 0 | 14 | 0 |
| 100% | 271 | 0 | 3 | 0 |

The five above-zero candidates all fail the 90% screen. At 95%, the highlighted cell also drops out. It has 259/259, 257/259 and 237/259 water pixels. Latitude and longitude as rounded by the survey shift 275 records across cell boundaries compared with its projected coordinates. At the starting cell, one record leaves and another enters. The combined median changes from 396 to 396.5 m and the range stays 392–402 m.

The sweep in [filters.csv](filters.csv) also reports single-season sites. At 100% water, 44 sites retain a positive 5 × 5 gap over 150 m, all represented by one survey year each. A clear classification alone does not establish persistence.

## What if the other NOAA layer is used?

The matching [ETOPO surface grid](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_elev_gtif/ETOPO_2022_v1_15s_N75W060_surface.tif) estimates depths of 80 and 388 m at the two ends, a change of 308 m. All 439 water-screened cells in that layer carry [source ID 1](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_surface_sid_gtif/ETOPO_2022_v1_15s_N75W060_surface_sid.tif), GEBCO 2022. The products can share underlying sources. Agreement here does not provide an independent measurement.

Of the 439, **17 have positive surface values** despite the absence of positive bed values. Eight survive the 100% water screen. Those eight have records from only one survey year each. Every one of the 17 has a negative surface value within its 3 × 3 square. This mismatch is sensitive to grid placement and source choice. See [all surface values](surface.csv) and [the cropped grid](surface.npz), where the numeric array is keyed `bed` to reuse the same tile reader.

The depth contrast cancels one additive offset per series. Local tides at different times, track offsets, point-versus-cell sampling, bottom detection, interpolation, grid resolution and source coverage can still contribute. There is no local error distribution here for a confidence interval. A co-registered multibeam swath and native source provenance would help separate these effects. **Do not navigate from these values.**

## Reproduce

Python 3.14 was used. From this directory, the following rebuilds the tables and figures offline after installing dependencies.

```sh
python3 -m pip install -r requirements.txt
python3 audit.py
python3 contrast.py
python3 surface.py
python3 figure.py
python3 profile.py
```

For a live re-fetch, run `python3 acquire.py` and `python3 optical.py` before rebuilding. The latter uses the shipped row and column list in cells.csv. The scripts cache downloads in the local tiles directory. The survey's original MD5, projected coordinate agreement, source grid registration, source IDs and scene transforms are checked. The crop contains the three required TIFF tiles clipped to rows 3276–3419 and columns 3180–3439. The unused northwest corner is missing. No tested square reaches it.

- [survey.npz](survey.npz) contains the original numeric ship columns and cropped bed and source grids. [masks.npz](masks.npz) stores the three Sentinel-2 classifications in the order returned by `optical.samples`, totalling 530,982 observations of 176,994 pixel centres.
- In [cells.csv](cells.csv) and [annual.csv](annual.csv), elevations and ship depths are negative underwater. A positive grid-minus-ship difference means a shallower estimate. The figures and [contrast.csv](contrast.csv) use positive depth downward. In contrast.csv, `excess` is grid change less observed change, `excess_pair` uses the closest pair across years per cell, and `lower` is the least possible excess under the stated neighborhood. A negative lower bound gives no assurance of a positive excess.
- [filters.csv](filters.csv) includes changes to minimum years, water coverage, square size and gap threshold. Thresholds are applied to the rounded cell table. Three decimals identify grid values for reproducibility and convey no claim of millimetre accuracy.

## Sources and reuse

- Sebastian Rosier (2025), [Fjord bathymetry data in the vicinity of the Eqalorutsit Kangilliit Sermiat glacier calving front, Southern Greenland](https://doi.org/10.5281/zenodo.15432859), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Numeric fields repackaged, grouped by cell and plotted here. Credit the survey when reusing derived tables and figures.
- NOAA NCEI, ETOPO 2022 [bed grid](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_bed_elev_gtif/ETOPO_2022_v1_15s_N75W060_bed.tif) and [source grid](https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/15s/15s_bed_sid_gtif/ETOPO_2022_v1_15s_N75W060_bed_sid.tif). See [MacFerrin et al., Table 1 and §3.10](https://doi.org/10.5194/essd-17-1835-2025).
- Contains modified Copernicus Sentinel data (2024–2026) via [Element 84 Earth Search](https://earth-search.aws.element84.com/v1/). [Sentinel-2 scene classification](https://sentiwiki.copernicus.eu/web/s2-processing) was sampled from tile 23VMH on [17 July 2024](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_23VMH_20240717_0_L2A), [5 September 2025](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_23VMH_20250905_0_L2A) and [7 September 2026](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2A_23VMH_20260907_1_L2A). For each summer the lowest scene cloud fraction was taken among IDs common to the first 100 results per box for 1 July–15 September. The two boxes were centred on (−45.81, 61.29) and (−46.33, 61.00), each extending 0.03° in longitude and 0.01° in latitude either side. The exact scene IDs are pinned in [optical.py](optical.py).
