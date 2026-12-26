# A second implementation

The second calculation was run by a separate AI agent without seeing the result tables or the original implementation. It was given the measurement definitions and input locations. This is an internal replication using the same extracts. It cannot verify the underlying data, historical boundary hypothesis or survey interpretation independently.

Run `python3 blind/check.py` in the project root. [Alaska](alaska.csv) uses the grid transform and pixel centres independently of the primary code. Every retained group here has at least 90 optical centres. The calculation keeps full precision before choosing the higher median at a repeated cell. All 36 residuals agree within 1.1 mm of the original rounded table.

[2022](viedma_2022.csv) and [2026](viedma_2026.csv) use the Viedma grid without imposing Alaska's photon or optical filters and include all finite beam intersections. The shift tables move all photon coordinates before regrouping into cells. The 63 exploratory offsets were chosen after inspecting the data. Compare with [the fixed-group test](../viedma/README.md). These tests use the same NASA ICESat-2, Copernicus, Tober and IceBoost inputs credited in [the study](../STUDY.md).
