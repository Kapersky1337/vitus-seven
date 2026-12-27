# Half a kilometre down

**Zeel Patel · 27 December 2026** · [Explore Patagonia](https://kapersky1337.github.io/vitus-seven/deep.html) · [Versión en español](https://kapersky1337.github.io/vitus-seven/profundidad.html) · [Methods, data and credits](atlas/) · [Watch 27 seconds](https://kapersky1337.github.io/vitus-seven/atlas/depth.mp4)

Across two lake sectors in Argentine Patagonia, 11,316 sonar readings fall within 475 matched 100 m squares. Median measured depth reaches 500 m in 121 squares. Depths inferred from two glacier reconstructions reach it in zero. [Follow 978 consecutive readings at Brazo Upsala](https://kapersky1337.github.io/vitus-seven/deep.html#readings) or [check the 475 comparisons](atlas/comparison.csv).

[Could changing the surface height fix it?](https://kapersky1337.github.io/vitus-seven/deep.html#geometry) Even setting the historical ice surface at survey lake level, median water depth exceeds both ice thickness estimates in 302 of 475 cells. Adding a third product leaves 218 of 472. The [geometric test](othermodel/GEOMETRY.md) assumes a common bed, position and grounded ice.

The field teams had already documented this deep water. This comparison tests a particular use of historical ice data. The calculations are reproducible, the geographic sample is limited, and external scientific review is pending. The [atlas](atlas/) explains source attribution and noncommercial share-alike terms.


For coverage, please link to the story. Credit the original measurements to Minowa, Schaefer and Skvarca and the comparison to Zeel Patel. The 18 m, 398 m and 848 m illustration uses the highest sonar median. Its size is exceptional. Neither glacier model is a navigation chart.

## Vitus Lake, Alaska · Notes for reporting and review

**Alaska study** · [The lake below the bed](https://kapersky1337.github.io/vitus-seven/bed.html) · [Methods and limitations](STUDY.md) · [Download the research note](bed-study.pdf)

**Zeel Patel · 26 December 2026** · [Interactive investigation](https://kapersky1337.github.io/vitus-seven/) · [Report a correction](https://github.com/Kapersky1337/vitus-seven/issues/new)

### A search for islands turned up a height puzzle

Six shapes kept appearing near the front of Bering Glacier in the same small part of Vitus Lake. To find out if they were land, I looked for measurements of what was under the ice. The more useful question turned out to be how far to trust a map of the glacier bed at a changing shoreline.

South of one shape, a 100 m model cell puts the bed at 83.03 m. NASA laser returns in the cell put a flat, lake-like surface at 13.37 m. The heights share an ellipsoidal reference. A bed underneath a lake should be lower than the surface. An estimate from a model of an earlier glacier can behave differently, particularly if the model used old glacier-edge heights to fill in gaps. A reviewer should check registration, boundary conditions and the intended date and use of the grid.

**What the numbers cover.** Two dates, 16 July 2025 and 13 August 2026. Eight beam tracks. In an exploratory screen of this small rectangle, 36 different model cells met the comparison rules. Eight put the modeled bed more than 50 m above the laser surface. These are adjacent, deliberately selected measurements. Extrapolating that fraction to Alaska would be unjustified. [Comparison and source data](crossing/README.md) · [Original study](https://doi.org/10.1029/2025JF008742) · [Bed archive](https://doi.org/10.25422/azu.data.22223923)

### A historical caution

USGS described unnamed islands here in 1993. Its survey figure ends south of all six footprints. The [map coverage check](prior/README.md#do-older-reports-of-unnamed-islands-cover-these-sites) explains why that report cannot identify or rule out these particular sites.

### What would settle the island question?

- **D** survives 27 of 42 usable dates under the stricter separation test. Its surface pattern recurs in approximately the same position from 2024 to 2026. A dated aerial showing the northern edge or a local account of that shoal would help.
- **C** shows a patch of high near-infrared contrast in summer 2026. Vegetation is possible. Even plants can live on debris covering ice. A close photograph or substrate observation could distinguish some explanations.
- **B** rises above nearby water along a single laser crossing. A narrow infrared boundary appears between 18 June and 1 July 2025 in the usable images. Relabeling one 20 m cell reconnects it on 1 July. A thin ice connection remains possible.

These letters are study identifiers. **No claim of first discovery, naming, permanent land or an exact date of emergence.** The six shapes do not overlap the island holes in one version of OpenStreetMap’s lake polygon. Earlier documentation may exist elsewhere, including local knowledge. Earlier satellite scouting of this area motivated the search. This work is exploratory and has not been independently field-verified or peer-reviewed. No affiliation with a source agency is implied.

### Figures, files and attribution

- [Height profile](crossing/profile.svg) · Zeel Patel using NASA ICESat-2 ATL08 and a cropped bed model from Tober et al. (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [data DOI](https://doi.org/10.25422/azu.data.22223923).
- [Three views of the boundary](separation/neck.svg) · [C through ten dates](substrate/signal.svg) · [1 September overview](frames/20260901.jpg) · Zeel Patel. Contains modified Copernicus Sentinel data (2024–2026).
- [Map comparison](prior/overlay.svg) · Zeel Patel. Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). Contains modified Copernicus Sentinel data (2026).
- [Google Earth](vitus.kml) · [GIS polygons](vitus.geojson) · [Coordinate table](separation/points.csv). These outlines measure optical signals on 1 September 2026. Unsuitable for navigation.

Please retain the source credits and limitations. Existing photographs and records only. Please do not travel to the ice for this project. Credit the analysis to Zeel Patel. The study used AI-assisted research and code. All comparisons are open for checking.
