# Were these six shapes already mapped?

Zeel Patel · Vitus Lake, Alaska · 26 December 2026

**Five footprints fall entirely in mapped water. The sixth, B, falls almost entirely on mapped glacier.** None touches an island cutout in the [Vitus Lake polygon](https://www.openstreetmap.org/relation/1553424). The control, Tsitus Island, overlaps one by 97%. This is a discrepancy with a specific map. It cannot establish discovery priority, what lies beneath a surface or whether a channel persists year-round.

![OpenStreetMap lake boundary compared with six September 2026 optical footprints and the Tsitus control](overlay.svg)

## What the maps show

Each row uses the full 1 September 2026 Sentinel-2 footprint. The last two columns measure the shortest edge-to-edge distance from that footprint to water in independently drawn lake outlines. Figures are rounded to the nearest 10 m for display. Source accuracy is coarser.

| Site | Area, ha | On OSM water | On OSM ice | To 2007–11 water | To 2016–19 water |
|---|---:|---:|---:|---:|---:|
| A | 2.36 | 100% | 0% | 2,070 m | 2,420 m |
| B | 6.72 | 0.81% | 99.19% | 1,330 m | 2,080 m |
| C | 4.04 | 100% | 0% | 580 m | 1,390 m |
| D | 5.88 | 100% | 0% | 1,100 m | 2,210 m |
| E | 4.52 | 100% | 0% | 630 m | 1,950 m |
| F | 3.44 | 100% | 0% | 460 m | 1,870 m |
| Tsitus | 143.86 | 2.94% | 0% | 0 m | 20 m |

- **OpenStreetMap.** I compared all 14 inner rings and the outer shore of relation 1553424 v10, plus [Bering Glacier](https://www.openstreetmap.org/way/461990960) v11. The [23 September 2026 edit](https://www.openstreetmap.org/changeset/189425375) concerns glacier retreat. The source imagery may be older. The check covers those geometries only. [Area intersections](map-overlap.csv) · [Centroids](map-points.csv)
- **Four historical lake outlines.** In [Rick & McGrath's Alaska inventory](https://doi.org/10.18739/A2MK6591G), all six footprints lie outside the mapped lake perimeter in each composite, from 1984–88 through 2016–19. Even Tsitus never appears as an enclosed island at its present footprint in these four outlines. [Their methods](https://tc.copernicus.org/articles/16/297/2022/) use multi-year Landsat imagery. The distances measure map differences, with no unique retreat dates implied. The four large Vitus features have LakeID RGI60-01.13635n325 and area above 80 km². Three contain self-touching rings. Two geometry repairs agreed in area to within 0.01 m² of symmetric difference. [Full results](rick.csv)
- **Glacier and name records.** All six centroids intersect [GLIMS](https://www.glims.org/glacierdata/) Bering Glacier boundaries G217991E60521N sourced to 15 August 2001 and 10 September 2010, and the [legacy USGS hydrography](https://www.usgs.gov/national-hydrography) glacier polygon. Its 2018 date is a record date. The newer 3DHP layer queried returned no match even for the control. Nearest [GNIS](https://www.usgs.gov/us-board-on-geographic-names/domestic-names) Island points are 1.70–4.73 km away. A name point does not describe a shoreline. The query covers Landforms and Historical Physical Points in 143.7–143.1° W, 60.07–60.30° N. [Queries by site](catalogs.csv) · [Names in window](names.csv)

**The most important counterexample is Tsitus.** Its center also intersects the 2001 GLIMS ice outline. The [USGS glacier history](https://pubs.usgs.gov/pp/p1386k/pdf/06_1386K_chugach.pdf) documents ice advancing over part of this known island. [Earlier lake research](https://pubs.usgs.gov/of/1993/0266/report.pdf) records small unnamed islands. Neither source identifies the six coordinates as discoveries. A dated local observation, flight image or additional map could resolve an earlier appearance.

## Do older reports of unnamed islands cover these sites?

[USGS Open-File Report 93-266](https://dggs.alaska.gov/webpubs/usgs/of/text/of93-0266.pdf#page=4) describes small unnamed islands in Vitus Lake. That makes a lake-wide claim about finding unnamed islands untenable. Its [Figure 2 on page 14](https://dggs.alaska.gov/webpubs/usgs/of/text/of93-0266.pdf#page=14) combines a map drawn from 1990 air photos with 1991 survey tracks. The northern border is marked 60°11′ N (60.18333°). Even the southernmost point in the six optical outlines is at 60.18724° N. All six sit **beyond the top of that map**. Figure 2 cannot identify or exclude any of them. Its A–D letters refer to sediment basins. [Latitude limits](extent.csv)

An additional [OpenStreetMap area query](https://api.openstreetmap.org/api/0.6/map.json?bbox=-143.385,60.16,-143.26,60.215) included nearby objects outside the lake relation. Tsitus was the only object in the [returned records](map-objects.csv) tagged as an island or islet. The API selects ways by their nodes. It can miss enclosing polygons and does not test historic deletions or other mapping services. Run `python3 prior/extent.py` to repeat the latitude and live area checks. Results may change. The extract in map-objects.csv is © OpenStreetMap contributors, [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

## Looking back through Landsat

In seven older images, **0 of 42 site-date comparisons** recovered a closed patch matching at least half the union of its area with today's footprint. On three recent dates, **18 of 18** did. These counts held across three near-infrared thresholds. The known Tsitus control also changed from 0/7 to 3/3. This comparison detects a change in the image pattern. Ice, cloud, shadows, water level and differences between sensors can connect or break a patch. The dates and sites are correlated.

1. I searched the [Planetary Computer Landsat Collection 2 Level-2 catalog](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) over −143.357, 60.187, −143.27, 60.20 for June–September of 1991–93 and 2007–10. I took the two Landsat 5 Tier 1 scenes per year with the lowest scene cloud, breaking ties by ID, plus two 1992 Tier 2 scenes below 6% cloud. The reference project supplies three Landsat 8/9 dates. The [manifest](early.json) and [399 individual rows](older.csv) include failed screens.
2. This exploratory screen retained clips with at least 10% [QA_PIXEL water](https://www.usgs.gov/landsat-missions/landsat-collection-2-quality-assessment-bands) in the full 7.2 × 6 km window. This favors visible water and does not guarantee a clear view. Retained dates were 28 June and 14 July 1991, 1 June 1993, 25 August 2007, 11 August 2008, 2 and 20 September 2010, 27 July 2025, and 28 July and 30 August 2026.
3. I sampled the reference at each 30 m cell center. In [stored Landsat units](https://www.usgs.gov/faqs/how-do-i-use-a-scale-factor-landsat-level-2-science-products), water required SWIR1 above zero and below 8,200, green above near infrared and near infrared below 9,600, 10,900 or 12,500. All other pixels counted as non-water. Eight-neighbor components touching an image edge were discarded. For each footprint, the score is its best intersection divided by union with any remaining component. Maximum early score across A–F was 0.046 rounded up, minimum recent score 0.628 rounded down.

## What remains to check

The [2018 and 2024 outlines](https://doi.org/10.5061/dryad.rjdfn2zrc) from [McGrath and colleagues](https://doi.org/10.1073/pnas.2513289123) are a closer test. The metadata describes manual mapping at 1:10,000. [Dryad requires login for downloads](https://blog.datadryad.org/2026/12/18/bots-force-dryad-to-require-log-in-to-download-open-data/). These polygons were not available for this comparison. An omitted interior ring could reflect digitizing conventions.

## Reproduce

From the project root with the main requirements installed, run the following. The map services are live, so their contents may change. The Landsat replay writes small clipped arrays under `tiles/`. The reference masks come from `laser/site_b.npz` and are checked against all seven published areas and centroids.

```sh
python3 -m pip install shapely==2.2.0 pyshp==3.2.0
python3 prior/maps.py
python3 prior/overlay.py
python3 prior/replay.py
```

For [Rick & McGrath's public archive](https://arcticdata.io/metacat/d1/mn/v2/object/urn:uuid:2bfb9fd2-db7f-448a-bc8c-addb5fa60aa9), extract AK_Lake_Outlines.zip and run the first line below. The second line is optional with the two Dryad shapefiles and matching .prj files. All comparisons use WGS 84 / UTM zone 7N, EPSG:32607. A hole is a gap inside an outer ring of mapped water. A zero distance may mean overlap.

```sh
python3 prior/inventory.py . AK_Lake_Outlines/AllLakes_AK.shp
python3 prior/inventory.py . Lake_Outlines_2018_102225.shp Lake_Outlines_2024_102225.shp
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The derived map-points.csv and map-overlap.csv are available under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Contains modified Copernicus Sentinel data (2026) via Element 84. Landsat imagery courtesy of the USGS. The table rick.csv derives from Brianna Rick & Daniel McGrath (2021), [Multi-decadal Glacial Lake Inventory in the Alaska Region between 1984 and 2019](https://doi.org/10.18739/A2MK6591G), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). GLIMS Consortium et al. (2005), [GLIMS Glacier Database, NSIDC-0272 v1](https://doi.org/10.7265/N5V98602), NASA NSIDC DAAC, Bering Glacier subset. All interpretations here are the project's own.
