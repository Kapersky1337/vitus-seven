# Did the low return recur?

The eight native-grid Alaska cells that exceeded 50 m on the original photon test were fixed before searching for further segment observations. NASA OpenAltimetry supplied 878 ATL08 segment estimates across 58 track dates on reference tracks 464 and 929. Twelve centres fall in these eight cells. All twelve are more than 50 m below the model mean. Only two cells have observations from more than one date.

R40C32 has a bed estimate of 92.291 m. Four passes from January 2024 through April 2026 gave 12.19–12.91 m. R35C64 has an estimate of 63.531 m and gave 12.66 and 12.80 m in January 2024 and July 2025. The six western cells, including R38C27, each have only one ATL08 date in this search. A centre can represent terrain on both sides of a cell boundary. Snow and lake ice are possible, especially in winter. No segment implies a sounding of the bottom.

ATL08 uses the same underlying laser observations as ATL03. Same-date agreement checks the processing. Earlier dates provide repeat measurements. Segment classification and cloud selection can make missing data nonrandom. Granule overlap with the rectangle does not guarantee any usable beam. The query concerns two tracks only.

From the repository root run `python3 repeat/compare.py` to regenerate [matches](matches.csv) from [all segments](segments.csv). For a fresh pull use `tracks.py` by absolute path from an empty scratch folder. [Requests](requests.csv) include the input ATL03 granule title, row count and ATL08 source URL for each attempted date. The frozen [NASA CMR list](catalog.txt) is broader than these two tracks. Run `catalog.py` only to replace it with a new search. CMR title suffixes identify catalogue records. OpenAltimetry chooses its own processing release.

Data courtesy of [NASA ICESat-2 and NSIDC](https://nsidc.org/data/atl08), via [OpenAltimetry](https://openaltimetry.earthdatacloud.nasa.gov/). Bed data from [Tober et al.](https://doi.org/10.25422/azu.data.22223923), CC BY 4.0.
