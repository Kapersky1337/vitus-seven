# The half-kilometre test

**Zeel Patel · 27 December 2026 · Lago Viedma and Brazo Upsala, Argentina**

In 121 of 488 matched 100 m cells, the median boat sounding reached **500 m**. The model-derived water depth reached that mark in **zero**. At 103 of those 121 locations, every available reading in the cell reached 500 m. The field researchers had already reported deep water in these lakes. The question here is how often that depth appears in a particular glacier model, evaluated over a particular sample of present-day water.

| Sector | Cells with soundings | Median at least 500 m | Every sounding at least 500 m | Model at least 500 m |
|---|---:|---:|---:|---:|
| Lago Viedma | 219 | 38 | 25 | 0 |
| Brazo Upsala | 269 | 83 | 78 | 0 |

Across the larger [optical screen](../worldtest/), including cells without soundings, the deepest central estimates are 405.64 m in 469 Viedma cells and 461.09 m in 768 Upsala cells. This is a glacier thickness product. Here we derive water depth by subtracting the modeled bed from a nominal lake elevation. The result is specific to these windows and filters. It does not imply the product never reaches 500 m elsewhere, or that anyone overlooked a lake.

**Why 500 m?** It is an exploratory round threshold chosen after examining the distributions. The [full sweep](thresholds.csv) covers 100 to 900 m. At 400 m, 208 matched cell medians and 20 model estimates reach the threshold. At 550 m the counts are 67 and zero.

## How stable is it?

[Individual cells](matched.csv) · [Subsets](counts.csv) · [Wider tests](stress.csv) · [Spatial blocks](blocks.csv)

1. **Uneven sampling.** 4,316 of 11,553 matched readings are at least 500 m. They are correlated. The headline gives each 100 m cell one vote. Taking the median within each occupied 10 m square first, then the median across squares, yields 122 deep cells instead of 121. Requiring at least five records, one within 25 m of the centre, and eight surrounding cells that also pass the optical and model screen leaves 68 deep medians among 189 matches.
2. **Outliers, uncertainty and grid shifts.** Of the 329 matches with eight screened neighbours, take the shallowest sounding in each cell and reduce it by 3.7%. Separately use the largest sum of model-derived depth and reported ice thickness uncertainty anywhere in the 3 × 3 square, then add 10 m for the lake level. In **70 cells** the adjusted soundings still reach 500 m while even that upper model scenario stays below it. There are 19 at Viedma and 51 at Upsala. Of the 189 more tightly sampled cells, 45 survive. These are deliberately adverse sensitivity tests. The allowances cannot represent every error source.
3. **Larger shifts.** Keeping the 3 × 3 optical requirement and expanding the model search to 11 × 11 cells leaves 231 of 329 with complete model coverage in the wider square. Of those, 68 still pass. Missing coverage is excluded. Wider neighbours need valid model data, irrespective of their optical classifications.
4. **Spatial dependence.** Grouping the 121 deep cells into 500 m squares yields at least five occupied squares at Viedma and eleven at Upsala across the 25 grid placements in 100 m steps. For the 70 stress-test locations the minima are three and six squares. Blocks need not be independent. None of these counts establishes lake area, water volume, navigation risk or statistical prevalence.

## How far do the observations extend?

[Selected source sequences](sequences.csv) · [Order-independent connectivity](links.csv)

Search the survey files for runs of consecutive source rows that are matched, are at least 500 m deep and have projected point spacing no greater than 20 m. Select the largest straight-line endpoint separation in each sector. In Upsala, source lines 7521 through 8498 contain 978 readings in 27 cells with endpoints 1,227 m apart. At Viedma, lines 4009 through 4099 contain 91 readings in nine cells spanning 543 m. The files do not establish timing. The along-sequence distance sums steps in file order and can include turns or repeated positions. There is no implied observation between records.

A separate test ignores source order. Link distinct positions with a reading at least 500 m deep when separated by at most 20 m. The largest connected group spans 1,169 m north to south at Viedma and 1,289 m at Upsala. This does not establish a continuous trench or a single survey pass.

## Reproduction and credit

Run `python distance/depth500.py` from the repository root with the project dependencies. The script re-reads the original survey rows, applies the frozen optical and model screen, computes each matched depth from the raster bands and checks every join against the earlier [boat comparison](../worldtest/sonar/). Depths are positive downwards. The nominal levels are 250 m in Viedma and 185 m in Upsala. Projected positions use UTM 18S. Source rows start at one and model rows and columns at zero.

The field survey, glacier inventory, elevation data and optical masks span different years. A track may sample only part of a cell. Overlap with model training data has not been ruled out. The survey authors have not verified this comparison.

Survey by [Minowa, Schaefer and Skvarca](https://doi.org/10.5281/zenodo.7112456), CC BY 4.0. [Field methods](https://doi.org/10.1017/jog.2023.42). IceBoost v2.0 by [Maffezzoli et al.](https://doi.org/10.5281/zenodo.17724512), CC BY 4.0. Derived tables filter, project and aggregate records and compare the model with field observations. Contains modified Copernicus Sentinel data (2025 and 2026). See the [parent source information](../worldtest/README.md) for imagery, model and reference level details.
