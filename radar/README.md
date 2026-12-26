# What was actually sounded?

Zeel Patel · Vitus Lake, Alaska · 26 December 2026

No point in either published block-mean radar bed layer falls inside any of the seven optical masks. For B, the nearest point in the 20 m layer is **258 m outside the edge**, on a 12 May 2021 IceBridge line. The corresponding gap at 50 m is 269 m. The model cell containing B's centroid gives a bed elevation of 33.88 m with a model two-sigma of 3.15 m. Neither the nearest measurement nor the interpolated cell independently determines the material beneath B.

[Point and cell results](radar.csv) · [Two-band GeoTIFF crop](bed-window.tif)

The [paper](https://doi.org/10.1029/2025JF008742) reports WGS84 ellipsoidal bed heights. The [archive](https://doi.org/10.25422/azu.data.22223923) documents conversion of the Copernicus DEM from EGM2008 to ellipsoidal height in data.zip/raster/COP30/README.txt. Its Gaussian process combines sparse sounding data and DEM surface heights along glacier boundaries as zero-thickness constraints. The notebook also constrains ice thickness to be nonnegative. A small model uncertainty can therefore occur away from any radar measurement. The individual roles of these constraints at B are unresolved.

Both the paper and the supplied raster indicate 100 m grid spacing. The distributed gp_interp.ipynb sets grid_res to 1,000 and pick_dsamp to grid_res. Its raster export is commented out. These results sample the actual released product. The 100 m model training run has not been independently reproduced.

The point comparison uses the authors' block-averaged picks with bed returns from the combined IRUAFHF2 and IRARES2 layers. The 20 m layer has 267,881 points in EPSG:3338 and the 50 m layer has 120,191 points in EPSG:4326. They summarize the same survey archive. Neither identifies every flight segment or the individual unaveraged picks. Distances are from the nearest published point to the 10 m cell footprint boundary, in UTM zone 7N. A blank model result means no finite grid value in the cell containing the centroid. No vertical conversion was applied. The domain distance uses the centroid and the perimeter of the published gp_domain.gpkg polygon in Alaska Albers. B is 541 m inside. C is about 5 m outside. This line defines model coverage and cannot locate individual training points.

From the project root after installing the [prior comparison dependencies](../prior/README.md), run the commands below. They retrieve selected members of the large public ZIP using HTTP byte ranges. They cache TIFFs and GeoPackages in the working directory. The crop preserves the grid, GeoTIFF values and EPSG:3338 coordinates, including a small pad around the study area. Band 1 is the model bed mean in metres and band 2 is its two-sigma in metres.

```sh
python3 radar/read_radar.py .
python3 radar/window.py
```

The derived CSV and native-resolution crop use [Tober, Christoffersen, Holt, Truffer & Larsen (2026)](https://doi.org/10.25422/azu.data.22223923), University of Arizona Research Data Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Their work is the source of the bed data. This spatial comparison is independent.
