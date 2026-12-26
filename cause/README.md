# How an old ice surface can show up in a bed map

Zeel Patel · Vitus Lake, Alaska · 26 December 2026

At the strongest [laser crossing](../crossing/), a published model puts the glacier bed **85.2 metres above a water-like surface**. Reconstructing the inputs gives a specific explanation. Along the outline of the glacier, the interpolation treats the surface height as ground height. Some of those points appear to have been on thick ice when the surface was measured. They now fall in apparent lake water.

**Changing only those edge heights is sufficient to produce a shift of this size in a local reconstruction.** We can trace the old surface into the released grids and rule out two simple coordinate explanations for the full gap. The exact contribution in the original production run remains open.

![Stereo observations at the largest discrepancy, with the later laser return and modelled bed](time.svg)

[Follow-up test](DELETION.md) · What happens when the points are removed entirely, without substituting a lake height?

## Follow one cell

R38C27 lies at 60.190239° N, 143.353909° W on the published grid. Its bed estimate of 98.551 m plus 5.420 m of modelled ice implies a surface of 103.970 m using the unrounded rasters. In March 2013, stereo imagery independently put the surface near 104 m. By late 2019 it was close to 22 m. In August 2026, 522 high-confidence photons on a single beam had a median height of 13.336 m.

| Position | Old model input or implied surface | 19 March 2013 | 23 December 2018 | 9 November 2019 |
|---|---:|---:|---:|---:|
| R38C27 | 103.97 m | 104.00 m | 36.66 m | 22.34 m |
| Nearest reconstructed edge point 1035 | 98.95 m | 96.37 m | 20.00 m | Masked |

[All 192 stereo samples](historical.csv) · [Laser records](cells.csv) · [Edge heights and water checks](shore.csv)

The dated values are medians of 11 × 11 directly matched 2 m ArcticDEM pixels. Only complete patches enter the chart, 31 of 32 at R38C27. These unregistered strips have different viewing conditions and possible height biases. The ice, debris and water surfaces can also change. The agreement in March 2013 cannot date the source pixel or establish centimetre accuracy. The stereo patch, laser track, model cell and edge point have different footprints. Heights throughout are metres above the WGS84 ellipsoid.

## Trace the input

[Tober and colleagues](https://doi.org/10.1029/2025JF008742) combined radar soundings with boundary heights to estimate the glacier bed. The [data and code](https://doi.org/10.25422/azu.data.22223923) contain a Bering Glacier record RGI60-01.13635 with source date 10 September 2010. This [inventory field](https://cluster.klima.uni-bremen.de/~fmaussion/misc/rgi_user_guide/docs/img/00_rgi60_TechnicalNote.pdf#page=13) describes an outline. The [Copernicus surface](https://doi.org/10.5270/ESA-c5d3d65) combines mainly 2011–15 observations with possible older fills. A retreating or advancing glacier can place a former edge over ice at a later acquisition.

Following the archived notebook, [geometry.py](geometry.py) simplifies the dissolved outline by 50 m, samples it at approximately 500 m intervals, removes intersections and two divide sections, and applies the domain mask. Point IDs retain the original zero-based ring indices. [The local sample](edge.csv) includes 135 reconstructed points. Of the 21 inside the optical tile, **19** have a water-like 10 m pixel on all five dates in 2025–26. Their archived surface heights range from 44.35 to 115.31 m. This is a pixel test, without a claim that every point is submerged.

At R38C27, the inferred interpolation node is 178 m from point 1035 and 992 m from the nearest archived 50 m block-mean radar bed pick. The [three cross sections](profiles.csv) sample normal to the chord through each point’s immediate neighbours. Positive distance runs into the former glacier. The point heights use the containing source pixel, as in the notebook. The profiles interpolate the source surface and list the containing node’s bed estimate separately. Even [just outside the model](outside.csv), the older DEM is 49.4–89.9 m higher than the laser medians in all 14 beam-cell pairs passing the same water, count and spread filters.

## Test the coordinates

The reconstructed outline predicts the released grid dimensions and upper-left corner. Its sampling nodes lie **50.00 m west and 4.03 m north** of the GeoTIFF pixel centres in Alaska Albers. Across all 3,661 finite cells in the [study crop](../radar/bed-window.tif), the sum of the released bed and thickness matches the archived DEM interpolated at these nodes to within 0.000023 m. At the pixel centres, median absolute disagreement is 1.39 m. This is a [numerical identity check](alignment.csv), independent of terrain accuracy.

| Assignment | Eligible cells | Bed higher than laser | More than 50 m higher | Maximum |
|---|---:|---:|---:|---:|
| GeoTIFF pixel centres | 36 | 12 | 8 | 85.215 m |
| Reconstructed sampling nodes | 33 | 11 | 7 | 85.215 m |

Both assignments rebuild the [eight beam crossings and water screen](../crossing/) from the same inputs. A [geoid check](datum.csv) gives a local EGM2008 separation of 12.01–12.20 m across both assignments. One missed conversion of this size cannot explain an 85 m discrepancy. Neither product required an extra conversion here.

## Change only the edge

The six adjacent cells in rows 36–38 and columns 26–27 pass both assignments. They share a nearby edge and two beams on the same pass. Their mean released bed is **91.22 m**, compared with a laser surface near **13.35 m**. This group was chosen because its discrepancies were large. It is one diagnostic case, without six independent replications.

[The experiment](counterfactual.py) fixes the radar data and covariance within each run. It replaces boundary values at the five-date water points with 13.37 m, a representative August water level and conservative upper bound if the ground is submerged. The other inputs stay fixed. The comparisons below are six-cell means in metres. Both examples use a 5 km radius and the archived notebook’s iteration 900 parameters.

| Radar bin width | Original edge | Water at eligible edge points | Drop | Initial RMSE vs published bed |
|---|---:|---:|---:|---:|
| 100 m | 78.59 | 0.94 | 77.64 | 13.66 |
| 1,000 m | 89.24 | 6.09 | 83.15 | 2.60 |

At R38C27 alone the modeled fall spans 79.97–90.62 m, with a median 85.05 m. All 80 substituted fits place this cell below its 13.336 m laser return, at 5.30–12.60 m. This is an intervention using the modern lake level, so agreement cannot provide a held-out prediction. The sensitivity table records this cell under the peak columns.

Across [80 parameter combinations](sensitivity.csv), the mean fell by **73.28–90.80 m** with a median drop of **82.09 m**. Initial RMSE ranged from 1.34 to 18.94 m. Applying just the three changes at points 1035, 1034 and 1033 reduced the mean by 72.36–107.79 m. Moving the identical changes to points 1027–1029, more than 2.6 km from the group centre, changed the mean by less than 0.91 m in every run. [Per-cell results](examples.csv) also include a single-point change and a radar-only fit.

These are sensitivity tests. None supplies corrected bathymetry. The local Gaussian process uses a zero mean and Matérn 5/2 covariance. It starts with the archived 50 m block means, either unchanged or reduced by coordinate-wise medians in 100, 500 or 1,000 m Albers bins anchored at zero. Radii are 3.5 and 5 km. The archived example prints length 1,765.476 m, amplitude 155.939 m and noise 10.45 m at iteration 900. Nine additional combinations use lengths 1,000, 1,500 and 2,000 m with noise 5, 10 and 15 m and amplitude 150 m.

The authors’ example uses raw picks, Verde reduction, a 1,000 m grid and a stochastic constraint against negative ice thickness. The released grid is 100 m. Our local test omits that stochastic step, uses fixed hyperparameters and approximates pick selection and reduction. A decisive follow-up would rerun the original 100 m pipeline with only the identified edge observations changed, then compare with independent depth soundings. Local bed change, sediment movement, grounded ice and return classification remain relevant. No inference about regional ice volume, island status or a global error rate follows here.

## Reproduce

Run from the project root using the project dependencies plus Shapely 2.2.0. The first block works offline.

```sh
python3 cause/registration.py
python3 cause/profiles.py
python3 cause/datum.py
python3 cause/counterfactual.py
python3 cause/figure.py
```

The [lattice extract](lattice.npz) contains native centres, node offsets, bed, thickness, two-sigma, flight IDs and block means with columns east, north, bed, surface and record ID. The [source crop](surface.npz) includes the notebook’s interpolation axes. Regenerate the extracts and observations below. Downloads use validated ZIP member ranges and remote raster windows. Use a clean working directory for source files. Rerun failed strip reads to reuse the local JSON cache.

```sh
python3 cause/fetch.py
python3 cause/prepare.py
python3 cause/early.py
python3 cause/datum.py --online
```

Repeat the offline block afterwards. The [early search](strip-selection.csv) includes all 23 returned strips covering all six sites through July 2016. The next nine strips use the [original August 2016–2019 query and quality rules](../history/). The [fixed points](strips.py) comprise three grid centres and three reconstructed edge samples.

## Sources

Derived from [Tober, Christoffersen, Holt, Truffer and Larsen (2026)](https://doi.org/10.25422/azu.data.22223923), data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [code licence](License_code_Tober.txt). Includes [Randolph Glacier Inventory v6](https://doi.org/10.7265/4m1f-gd79), [NASA ICESat-2 via OpenAltimetry](../crossing/), modified Copernicus Sentinel data (2025–26) and the [NGA EGM2008 grid distributed by PROJ](https://cdn.proj.org/).

[Copernicus attribution](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM)
produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Stereo samples derived from Porter et al. (2022), [ArcticDEM – Strips, Version 4.1](https://doi.org/10.7910/DVN/C98DVS), Harvard Dataverse, CC BY 4.0. DEMs provided by the Polar Geospatial Center under NSF-OPP awards 1043681, 1559691, 1542736, 1810976, and 2129685. Geospatial services and access provided by the Polar Geospatial Center through NSF-OPP awards 1043681, 1559691, 2129685 and 2434541. [Full acknowledgements](../history/).
