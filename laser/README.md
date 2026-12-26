# A laser crossing at Vitus Lake

Zeel Patel · 26 December 2026

One ICESat-2 pass on 13 August 2026 found a surface about **1.9 m above nearby lake returns** along part of footprint B. The satellite cannot tell us from this profile whether the surface is grounded land, ice or debris. The result applies to this crossing. It does not validate the other five sites.

## Evidence

Two adjacent terrain estimates from [NASA ICESat-2 ATL08](https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl08?date=2026-08-13&minx=-143.375&miny=60.186&maxx=-143.278&maxy=60.204&trackId=929&beamNames=gt1l&beamNames=gt1r&beamNames=gt2l&beamNames=gt2r&beamNames=gt3l&beamNames=gt3r&outputFormat=json) on track 929, beam gt2r, fall inside B on all five optical masks. [Profile rows 9–12](profile.csv) read 13.420, 15.282, 15.314 and 13.307 m. The two higher segment centers are about 100 m apart. Their mean exceeds the flanking mean by 1.935 m. The southern flank maps to B in the wider 26 July mask and to water on the other four dates. Segment estimates include a neighborhood around the center.

We checked the [individual photon returns](https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl03?date=2026-08-13&minx=-143.35967599999998&miny=60.19182&maxx=-143.351676&maxy=60.19782&trackId=929&beamNames=gt2r&outputFormat=json) from the same overflight. For each Sentinel-2 mask the interior consists of pixels whose eight neighbors are also in B. Nearby comparison returns are over optically classified water 30–200 m from the nearest B pixel center. The [interior medians](laser-b.csv) are 15.29–15.36 m across the five masks, compared with local water medians of 13.38 m. Under the 1 September mask, 204 high-confidence interior returns have median height 15.355 m against 13.381 m for 3,309 water returns. Photons cluster along the beam and are not independent samples.

The whole-mask contrast varies from 0.12 to 1.90 m. The wider outlines include many lake-level returns. The erosion check is exploratory. Optical scenes and the laser track were recorded on different days and their positions may not align perfectly. The ATL03 and ATL08 products share one underlying measurement.

At C a [16 July 2025 pass](https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl03?date=2025-07-16&minx=-143.352376&miny=60.185396&maxx=-143.344376&maxy=60.191396&trackId=464&beamNames=gt1l&outputFormat=json) on track 464, beam gt1l, touches the eastern edge. The 1 September 2026 mask includes 71 high-confidence returns in three pixels, all removed by one-pixel erosion. Their median differs from nearby water by less than a centimeter. This [edge case](laser.csv) offers no reliable evidence about the interior. These are selected crossings. The search did not establish complete coverage or absence of returns elsewhere.

## Reproduce

The archived products come from NASA OpenAltimetry. [ATL03 heights](https://nsidc.org/data/data-access-tool/ATL03/versions/7) are relative to the WGS84 ellipsoid. Only relative heights on one pass are interpreted. Files gt2r.npz and gt1l.npz contain the full High series returned for the linked windows in latitude, longitude and height order. The optical mask archives contain the matched footprint and water mask per date in that order, on the 600 × 720 grid in EPSG 32607 with 10 m cells, west 367500 and north 6677400. Each photon is assigned to its containing cell. The photon chart table measures northing relative to 6675443.3 m.

Use numpy, scipy, pyproj and requests as in the parent project. These scripts run offline. Append `--online` to compare each input with its public API response. Exact URLs are saved alongside the extracts.

```sh
python3 profile.py
python3 laser.py --b
python3 laser.py
```
