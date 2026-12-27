# Could changing the surface height fix it?

**Zeel Patel · 27 December 2026 · Patagonia · v2.1**

[Try the test](https://kapersky1337.github.io/vitus-seven/deep.html#geometry) · [Datos en español](https://kapersky1337.github.io/vitus-seven/profundidad.html#geometry) · [All cells](geometry.csv) · [Calculation](geometry.py)

At the deepest median in the sample, the survey found 848.44 m of water. The three estimates of historical ice thickness are 206.33 m, 338.67 m and 503.15 m. If ice sat on the same bed and its top reached at least the later waterline, even the thickest estimate falls 345.29 m short. This is an unusually large difference. [Inspect this location](https://kapersky1337.github.io/vitus-seven/deep.html?cell=Viedma-R518C345#map).

## The geometric check

At a single position, let B be the bed elevation, L the lake surface at survey time, and S the earlier ice surface. Assume the bed stayed fixed and ice reached the bed. Water depth D equals L − B. Ice thickness T equals S − B. Then

**T − D = S − L.**

If S ≥ L, then T ≥ D. Moving the old ice surface down to the waterline is the most generous permitted choice for a given thickness. A measured depth larger than that thickness cannot be reconciled by adjusting the surface alone while retaining those assumptions. No geoid, assumed absolute water elevation, or surface file enters the subtraction.

This is exact at a single common point. Here we apply it as a diagnostic across 100 m squares. A track median can sample a trench that the thickness grid averages away. If the ice floated, a water cavity could occupy part of the column. Bed changes, differing lake levels, spatial offsets, dates and model inputs also matter. We do not know the historical grounding state of each cell. A positive gap flags a conflict between the inputs and assumptions. It cannot identify a unique error source. Passing the test does not demonstrate that the reconstruction is accurate.

## All eligible cells first

| Median sounding exceeds | All matched | Median ≥500 m | Viedma ≥500 m | Upsala ≥500 m |
|---|---:|---:|---:|---:|
| Both IceBoost and Farinotti thicknesses | 302 / 475 | 121 / 121 | 38 / 38 | 83 / 83 |
| Both plus Millan | 218 / 472 | 115 / 121 | 38 / 38 | 77 / 83 |
| Three with stress allowances below | 119 / 472 | 86 / 121 | 17 / 38 | 69 / 83 |

The 500 m subgroup was selected using measured depth. This favours large differences. The wider comparison includes shallow cells. Across the full three-product sample the median of depth minus the largest thickness is **−11.99 m**. In the 121 deep cells it is **+151.05 m**. The grid products need not be independent. All six deep exceptions in the three-product comparison occur at Brazo Upsala. The smallest gap against the larger of the first two estimates in the 121 is 86.99 m.

**Stress allowances.** Replace the median with the shallowest sounding in that square, reduce it by 3.7%, add the reported IceBoost thickness uncertainty to IceBoost, then add 25 m to the largest of the three thicknesses. Check whether the reduced sounding is still deeper. The allowances are sensitivity choices. They do not cover all uncertainty. With only the adjusted shallowest sounding and no thickness allowances, 107 of the 121 exceed all three estimates. This is a different test from the [neighbouring cell analysis](README.md).

## Reproduction

Run `python othermodel/geometry.py` at the repository root after installing the [study dependencies](../requirements.txt). The complete `python replay_study.py` run also regenerates the upstream comparison and checks these counts.

- Source depths and minima come from [Minowa, Schaefer and Skvarca](https://doi.org/10.5281/zenodo.7112456), grouped using the [survey procedure](../worldtest/sonar/). IceBoost v2 thickness and its uncertainty come from [the screened cells](../worldtest/cells.csv).
- [Inputs](inputs.csv) contain the paired Farinotti thickness and the mean of four aligned 50 m Millan pixels. All four must be valid. Three of the 475 cells lack complete Millan coverage. These are thicknesses. No third glacier surface or implied lake depth is constructed.
- [Output](geometry.csv) uses metres. Columns gap2 and gap3 subtract the largest available thickness in each specified set from the median. Blank gap3 or stress indicates missing coverage. The stress column subtracts the maximum after adding IceBoost uncertainty from 96.3% of the shallowest sounding. The table above counts stress values strictly above 25 m. The interactive slider instead adds the chosen allowance to central thicknesses only.
- [Source teams, terms, downloads and full citations](README.md#attribution-and-rights). The derived comparison is shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This self-published analysis awaits external scientific review.
