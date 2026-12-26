# The lake below the bed

**Zeel Patel · Research note and reproducible data · 26 December 2026 · v1.1.0**

[Interactive report](https://kapersky1337.github.io/vitus-seven/bed.html) · [Six-page note](bed-study.pdf) · [Replay status](https://github.com/Kapersky1337/vitus-seven/actions/workflows/replay.yml) · [Report a correction](https://github.com/Kapersky1337/vitus-seven/issues)

## Alaska

A glacier bed inferred from radar and a boundary condition sits above a flat, water-like surface at part of the Bering Glacier margin. Eight of 36 screened cells exceed the laser by over 50 m. The maximum is 85.215 m at R38C27. A reconstruction identifies a mechanism capable of producing that discrepancy. A sequence of old surface heights along a glacier outline can be treated as ground even where substantial ice may have been present. A surface-height match alone cannot establish the material underneath.

- [Laser and optical screen](crossing/). The 13 August 2026 return at R38C27 is 13.336 m. The supplied grid gives a mean bed of 98.551 m. The nearest archived 50 m radar bed pick is almost a kilometre from the inferred node. Requiring a positive gap of this magnitude over a whole 5 × 5 square would reject the example. [Repeat segment search](repeat/) includes two cells with multiple dates.
- [Source reconstruction](cause/). Bed plus supplied thickness matches the archived elevation grid to within 0.000023 m at a reconstructed offset across 3,661 valid cells. Reassigning the observations to those nodes retains seven gaps above 50 m and the same maximum. One local EGM2008 conversion is about 12 m. Neither adjustment accounts for the peak.
- [Controlled model experiment](cause/counterfactual.py). In 80 local fits, changing only nearby water-affected boundary values lowers the six-cell average by 73–91 m. Matching changes to three distant points shift it by less than a metre. The single-cell median reduction at R38C27 is 85.05 m. The modern water level enters this intervention. The fit is a test of sensitivity, not independent validation.
- [Removal without a lake level](cause/DELETION.md). Across every combination of the five reconstructed boundary points within 1 km, removing one or two never puts R38C27 below the laser. Removing all five does in 80 of 80 fits. The resulting heights vary widely.
- [Substituting thickness](triangulate/). Alternative inputs on common coverage remove the four >50 m discrepancies retained in that subset. The other four flagged Alaska locations lack complete alternative coverage. These differences do not identify the correct depth.

**What could disprove this explanation?** Recreate the original 100 m fit with and without the suspected margin constraints. A small change in that run would weaken the explanation. Survey the actual footprint at 60.190239° N, 143.353909° W. A transition in surface type, a mismatched footprint or a displaced reference grid could change the physical interpretation. [Report a check](https://github.com/Kapersky1337/vitus-seven/issues) with location, date, coverage and vertical reference. There is no claim of island discovery or corrected bathymetry.

## Comparison sites

|Test|Result|Interpretation|
|---|---|---|
|[International screen](worldtest/)|9 of 6,292 eligible cells >50 m above reference, all at Viedma. Zero of 3,771 with complete screened neighbours.|Selected edge cases, no global frequency estimate.|
|[Viedma laser tracks](viedma/)|Two beams show 183.3 m in one native cell. No >50 m comparison meets both Alaska laser thresholds.|Different edge and surface processing may be involved.|
|[Boat soundings](worldtest/sonar/)|A selected interior Viedma cell has a 450.43 m depth discrepancy. The median across all 219 matched cells is 118.80 m. Across 269 Upsala cells it is 49.35 m.|Independent field measurements used as a comparison. Overlap with training data is unknown.|
|[Southern Greenland](polar/)|A global grid deepens by 302.35 m where two ship surveys give 21 and 21.5 m.|A separate profile test. Prior researchers had already used these measurements to revisit the fjord floor.|

## Reproduce

Use a fresh Python 3.14 environment. Install dependencies once. Numerical replay then works offline in a temporary copy.

```sh
python -m pip install -r requirements.txt
python replay_study.py
```

[The replay](replay_study.py) recomputes the local tests from frozen inputs and checks the report values. It does not re-download observations, retrain the original glacier models or establish ground truth. [A second implementation](blind/) independently recomputes the photon joins from the same inputs. Source retrieval and sensor-specific limitations are documented in the linked methods folders. Online refreshes depend on archive availability and can change results as data are revised.

## Credit and status

Cite as **Patel, Zeel (2026). The lake below the bed. Glacier margin comparisons from Alaska, Patagonia and Greenland. Version 1.1.0.** [Public release](https://github.com/Kapersky1337/vitus-seven/releases/tag/v1.1.0).

Project direction and publication by Zeel Patel. AI tools performed the implementation, data processing, modeling, internal replication and drafting. The original survey teams collected the observations. This exploratory release has not undergone independent human verification or peer review. No institutional endorsement is implied.

[Alaska source notices](cause/README.md) include Tober et al. (2026) and ArcticDEM strips from the Polar Geospatial Center. Laser observations are from NASA ICESat-2, NSIDC and OpenAltimetry. [Thickness inputs](triangulate/README.md) include Farinotti, Millan and IceBoost. [International source notices](worldtest/README.md) cover Maffezzoli et al., RGI and Copernicus. Contains modified Copernicus Sentinel data. Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA, all rights reserved. [Patagonia](worldtest/sonar/README.md) credits Minowa, Schaefer and Skvarca. [Greenland](polar/README.md) credits Rosier, NOAA ETOPO, BedMachine and prior work by Dachauer et al. Full citations, alterations and source-specific terms are in the individual folders. Source rights remain with their respective holders.
