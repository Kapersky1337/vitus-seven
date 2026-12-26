# Can we match the interiors without using the shoreline?

**Zeel Patel · 26 December 2026 · Vitus Lake, Alaska**

**The same fine-scale pattern recurred inside site D.** From 21 September 2024 to 11 September 2026 the best match moved one 10 m pixel north. The median match on nearby Tsitus Island moved exactly the same amount. With that common shift removed, the pattern lined up on the original grid. The measurement supports a recurring surface feature. It cannot establish dry land, grounding or a maximum speed.

We compared every pair of six dates. No target peak hit the search boundary. Reversing the images reversed the combined shift exactly on all 30 comparisons. The same six images recur in these comparisons, so they are not independent trials.

|Site|Matches exactly at control shift|One pixel away|Pairs beating all unrelated locations|Two-pixel offsets recovered within one pixel|
|---|---:|---:|---:|---:|
|C|12 / 15|3 / 15|13 / 15|58 / 60|
|D|8 / 15|7 / 15|15 / 15|59 / 60|

**Where the test struggles.** At D, four one-pixel residuals exceeded the 95th percentile of the control scatter. They leave room for real motion, changing surface conditions or imperfect image alignment. The median combined correlation at D was only 0.34. Of the 60 deliberate offsets, just 37 were recovered exactly. For C, two comparisons spanning 2024 to 2026 matched at least one unrelated location better than C itself. Treat that longer interval at C as inconclusive.

|Single-band check|C within one pixel of Tsitus shift|D within one pixel of Tsitus shift|
|---|---:|---:|
|Green texture|14 / 15|15 / 15|
|Near-infrared texture|14 / 15|15 / 15|
|Green without filtering|11 / 15|14 / 15|
|Near infrared without filtering|13 / 15|12 / 15|

The six dates were 21 September 2024, 8 and 28 July and 1 September 2025, and 1 and 11 September 2026. A fixed location could reflect a shallow lake bed, trapped debris or ice as well as land. We cannot follow individual objects between these snapshots.

[Combined tests](tests.csv) · [Individual band measurements](shifts.csv)

## What the test measures

We chose six low-cloud local windows on tile 7VCG with acquisitions near 20:58 UTC. They include three September dates outside the four Sentinel-2 dates in the original study. Each pair reuses the same sensor family and fixed sites. This tests a different feature in the images, with no independent field measurements.

**Interior only.** Begin with the [fixed footprints](../separation/README.md). Keep only locations where all six dates have shortwave infrared band 11 values of at least 450 and scene classes 2 or 4–7. Repeat each native 20 m classification over its four aligned 10 m cells. Require every cell in a 9 × 9 square to qualify. The 80 pixels left at C and 164 at D allow a three-pixel search and a one-pixel filter in any direction without touching a pixel outside the common mask. The same fixed mask at both dates favors persistent interiors and excludes possible displaced material beyond the search window.

**Texture.** At each 10 m pixel, subtract the average of its 3 × 3 neighborhood. Match these local brightness differences using normalized cross-correlation, separately in band 3 (green) and band 8 (near infrared). Average the two scores equally at each of 49 trial shifts within ±3 rows and columns. Choose the highest. Check the reverse direction. The original, unfiltered band results are included as a sensitivity check. Columns and rows increase east and south. A zero shift means the grid-aligned pixels matched best. It cannot exclude subpixel shifts.

**Control.** Repeat each match using the exact same template shape at 50 C-shaped and 26 D-shaped locations inside Tsitus, a known island assumed stationary for this test. These template centers lie on a regular lattice and their base patches do not overlap within a shape. Their search windows can overlap. Subtract the median Tsitus offset for that shape and pair, separately along each axis. The radial residual is in pixels. The 95th percentile of the residuals among the control patches describes their empirical scatter. It is not a confidence interval for either target. Terrain texture, illumination, wetness and image alignment can differ between sites.

**Two failure tests.** First, try to match each target template to every Tsitus control location, searching the same 49 shifts. The number of these unrelated locations that equal or beat the target's score appears in `wrong_ge`. Second, offset the starting template by two pixels north, east, south or west. Count how often the measured shift recovers that deliberate offset after the Tsitus correction. These four checks per pair share imagery and only test sensitivity to offsets inside this small window.

**Columns.** In [tests.csv](tests.csv), `corr` is the maximum mean correlation and `zero` is the unshifted score. The `gap` measures the lead over the strongest alternative outside the immediate eight neighbors of the peak. The `agree` flag requires forward and backward shifts to cancel exactly. The `edge` flag identifies peaks at the search limit. Control summaries include `median_y`, `median_x`, `control_95px` and `control_le1`. The latter counts patches with residuals up to one pixel. The four deliberate offsets are summarized by `recovered_exact` and `recovered_le1`.

## Reproduce

Run `python analyze.py` followed by `python compare.py` and `python check.py` here with NumPy and SciPy installed. The [compact archive](patches.npz) contains the common masks and source pixels within them. To rebuild the archive, install the [full requirements](requirements.txt), keep the adjacent [separation directory](../separation/) and run `python obtain.py` followed by `python pack.py` in a working copy. The download uses TIFF byte ranges and caches local windows. Retry interrupted transfers by rerunning the command.

Contains modified Copernicus Sentinel data (2024–2026), via [Earth Search](https://earth-search.aws.element84.com/v1/). See the [Sentinel-2 mission description](https://sentiwiki.copernicus.eu/web/s2-mission) for band resolution and registration. [Van Wyk de Vries and Wickert (2021)](https://tc.copernicus.org/articles/15/2115/2021/tc-15-2115-2021.html) discuss normalized correlation in glacier feature tracking. The implementation here is a small exploratory comparison.
