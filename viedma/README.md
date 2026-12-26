# The direct Viedma laser check

**Zeel Patel · Lago Viedma, Argentina · 26 December 2026**

These two crossings use WGS84 ellipsoid heights throughout. The [optical screen](../worldtest/) instead subtracts a geoid and a nominal 250 m lake level. The numbers differ. Here a flag means an exploratory beam and grid intersection with a gap over 50 m. **None passes both of the original Alaska photon criteria** of at least 100 returns and a 10th to 90th percentile spread at most 0.5 m.

![Viedma profile and plan view](tracks.svg)

## Two different tracks

|Date and beam|Row, column|High-confidence photons|Median m|Middle 80% span m|Bed minus laser m|
|---|---|---:|---:|---:|---:|
|2022-05-20 gt1l|497,353|198|267.097|0.727|147.186|
|2026-05-23 gt3l|498,352|118|267.344|1.179|183.302|
|2026-05-23 gt3r|498,352|40|267.326|0.241|183.320|
|2026-05-23 gt3l|498,351|29|267.373|0.523|225.084|

In 2026 the two beams through R498C352 were both inside the historic outline. They hugged opposite sides of the model cell. The model's implied bed here is 450.646 m above the ellipsoid. In adjacent R498C351 every one of the 29 photons lies within 1 m of its eastern edge over a northing range of only 12 m. The 225 m peak is a fragile comparison.

In 2022 a different beam crossed a nearby cell. Of 198 photons, 85 lie inside the historical outline. Those alone have a median of 267.084 m. Adjacent R497C352 and R497C353 share the same four archived model values. R497C353 has only about one third of its area inside the outline. The 2022 change across a cell boundary is a warning about gridding. It cannot establish the depth change below the lake.

## Try to break it

- [All beam and cell pairs](pairs.csv) report the native gap and a bilinear sensitivity check. Bilinear interpolation at individual photon coordinates only uses locations with finite supporting nodes. A subset result can differ from the full group. [Outline distances](outline.csv) use the RGI geometry distributed with the [model comparison](../worldtest/viedma-source.json).
- [Fixed photon groups](shift.csv) move together over the native and bilinear surfaces in 10 m increments. Missing support invalidates the whole group here. In a ±10 m square the minimum native median gap for R498C352 is +183.275 m for gt3l and −25.444 m for gt3r. The corresponding smallest bilinear gaps are +163.103 and +61.945 m.
- [A second implementation](../blind/) instead shifts every photon before regrouping the entire pass. The highest residual can move to another cell. Persistence somewhere under this test can coexist with a fragile result at one location. None of these adjustments specifies an actual geolocation error.
- The [survey comparisons](../worldtest/sonar/) include one poorly overlapped above-water flag, and a different, well-sampled interior site where both estimates put the bed underwater.

## Reproduce

Run `python3 viedma/profile.py`, `python3 viedma/outline.py` and `python3 viedma/figure.py` from the repository root. The only required laser inputs are four [OpenAltimetry ATL03](https://nsidc.org/data/atl03) extracts. Each compressed file contains its source URL and the latitude, longitude and height of returns classified High. Run `beams.py` without the four files to re-fetch them. RGI60-17.05076 uses EPSG:32718 with the cropped lattice beginning at native row 469, column 319. Model cells here and elsewhere are zero-based.

Track discovery used a NASA CMR [granule search](catalog.py) and [ATL08 segment queries](requests.csv) to locate crossings near the previously flagged patch. Of 64 attempts, 38 returned data or empty responses and 26 were unavailable. [The returned segments](segments.csv) are included for provenance only. We selected tracks 895 and 1055 for targeted ATL03 retrieval. The search was incomplete. Running `tracks.py` in a fresh scratch directory by absolute path refreshes the ATL08 queries. Run `catalog.py` only to replace the frozen catalogue.

Laser data courtesy of NASA ICESat-2 and NSIDC via OpenAltimetry. IceBoost v2.0 by Maffezzoli et al., CC BY 4.0. Contains modified Copernicus Sentinel data (2025–26). [Data attribution](../worldtest/README.md).
