# Can the discrepancy disappear without supplying a water height?

Zeel Patel · Vitus Lake · 26 December 2026 · Supplement to [version 1.0.0](https://github.com/Kapersky1337/vitus-seven/releases/tag/v1.0.0)

Yes, in a local reconstruction. The original [boundary intervention](README.md) assigns a modern lake height to suspected wet points. The result naturally depends on that choice. This follow-up removes measurements and refits. **No lake height or water mask enters the fit.** The location and hypothesis were selected after seeing the first results. This is an exploratory test, with no claim of prospective validation.

## The five points

Use the same six cells, inferred node locations and 80 parameter combinations as before. Five reconstructed boundary points lie within 1 km of the six-cell centre. Their IDs here refer to positions in the reconstructed stream of vertices. The production model may differ. Each position separately passes the optical water check on all five dates.

|Vertex|Latitude|Longitude|Source elevation m|
|---|---:|---:|---:|
|1033|60.1865131|−143.3453015|99.452|
|1034|60.1892153|−143.3525131|98.969|
|1035|60.1899143|−143.3578909|98.947|
|1036|60.1876202|−143.3617486|67.981|
|1037|60.1871692|−143.3706432|54.465|

For every subset, omit the selected points from the Gaussian process, keep covariance and radar observations unchanged, and estimate the bed in R38C27. Compare that estimate *afterwards* with the 13.336 m laser reference. A prediction below the reference is physically compatible with submergence at that level. It cannot establish the true depth.

|Removed|Subsets|Fits|Below the laser|
|---:|---:|---:|---:|
|0|1|80|0|
|1|5|400|0|
|2|10|800|0|
|3|10|800|5|
|4|5|400|61|
|5|1|80|80|

All five successes in the three-point group omit 1033, 1034 and 1035. The 61 successes in the four-point group omit 1034–1037. These counts show how dependent the fit is on which edge observations remain. They are correlated calculations, not probabilities.

## Spatial controls

With the zero prior mean, withholding all five lowers the R38C27 prediction by 96.63–302.94 m across the 80 cases. The resulting estimates span **−199.72 to −4.86 m**. Their spread is a warning against treating a model deprived of nearby data as a depth survey.

Removing the next five by distance instead changes the result by at most 4.03 m in absolute value. Removing the farthest five changes it by at most 0.51 m. A separate distance sweep removes the nearest one through nine, with constant prior means −100, 0 and +100 m. All 240 fits without the nearest five fall below the laser. The largest is 5.37 m. These prior means are sensitivity choices, not estimates of local ground elevation.

The edge can control the local answer. Deleting five points also leaves a wide interpolation gap, so this experiment cannot decide which individual points are wrong or whether other explanations contribute. The decisive test would use the actual 100 m production fit with these geographic locations identified, alternate outlines and independent sounding data.

## Reproduce

Run `python cause/omit.py` from the repository root. [The code](omit.py) uses a partitioned inverse to refit after deletion and checks the five-point result against a fresh factorisation for all 80 settings. [All 2,560 subset outcomes](subsets.csv) use the zero prior mean. The run number is the one-based data row of the [parameter table](sensitivity.csv), excluding its header. [Distance sweep and controls](deletion.csv) report both the six-cell mean and the value at the original peak position. Heights are metres above the WGS84 ellipsoid. [Data, model differences and original credits](README.md).
