# Improvement of "Aversion to Hiring Algorithms: Transparency, Gender Profiling, and Self-Confidence" (Dargnies, Hakimov and Kübler)

Management Science, 2024, https://doi.org/10.1287/mnsc.2022.02774.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors posted the
workers' survey answers and Stata code. This repository holds a Python translation of their Stata steps, from the stacked survey answers
to Figure 1 (the share of workers who choose the hiring algorithm in each treatment), the tests of the text and Table 4, columns 1 and 5,
with its checks. Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1287/mnsc.2022.02774 (journal). An accepted manuscript is at EconStor:
  https://www.econstor.eu/handle/10419/333699.
- **The authors' replication package**: the journal's supplemental material for the article, https://doi.org/10.1287/mnsc.2022.02774
  (file mnsc.2022.02774.zip). The journal's terms limit its use to verification. The publisher's page refuses automated downloads, so a
  person downloads it in a browser. The files used, with their checksums, are listed in `improved/inputs/SOURCES.tsv`. The survey
  answers in the package hold participants' platform identifiers and network addresses; the program reads them only to match rows
  and prints none of them.

## Running

Python 3.11 with numpy, pandas, openpyxl, scipy and statsmodels. Unzip the package and put its folder
`replication_package_MS-SPI-22-02774` at `improved/inputs/package`. From `improved/`:

    python3 code/run_all.py inputs          # writes out/checks.txt and out/figure1_shares.csv
    python3 test/test_must_fail.py inputs   # tests that must fail

The first command prints the three shares, the two tests and the number of failed checks. It stops with a message if an input is missing.
