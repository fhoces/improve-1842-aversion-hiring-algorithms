# Improvement report: Aversion to hiring algorithms

| | |
|---|---|
| Study | Aversion to Hiring Algorithms: Transparency, Gender Profiling, and Self-Confidence |
| Authors | Marie-Pierre Dargnies, Rustamdjan Hakimov, Dorothea Kübler, 2024 (Management Science) |
| Version used | Accepted manuscript of the article (EconStor, https://www.econstor.eu/handle/10419/333699), with the authors' replication package at the journal (https://doi.org/10.1287/mnsc.2022.02774, supplemental material) |
| Census score before | 3 of 6: licensed software: the authors publish the answers of the participants and their analysis code, and the code needs Stata |
| Census score after | 6 of 6: the main number is computed again from the participants' answers as the authors posted them, and matches; mark "our translation; raw answers as the authors posted them; the baseline arm is proven by the session dates, the two treatment arms rest on the authors' treatment code" |
| Date | 26 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 4.16 dollars at API list prices: 2.06 for the searches, the code and its checks and 2.10 for the second check and this repository |

## 1. Summary
The authors posted the workers' answers and Stata code, so the analysis could not be run without a licence. A Python translation of the authors' Stata steps now goes from the stacked survey answers to Figure 1: 59.13 percent of workers choose the algorithm when it does not use gender (149 of 252), against 46.67 percent in the baseline (119 of 255), as printed, with p<0.01 by both tests the authors name. The answers as recorded are raw data, so the level is 6. The one input made by hand is a treatment code per row. The dates prove it for the baseline rows, and agree with it for the others.

## 2. What the authors published
The journal's supplemental material holds a replication package: the workers' and managers' analysis files in Stata format, the Stata code for every table and figure (replication.do), a second Stata file that describes how the analysis files were made from the raw answers, the raw answers as Excel workbooks, the Qualtrics survey programs, the instructions, a README, and the Stata output of Table 4 column 5. The project lead downloaded it under the journal's terms, which limit its use to verification. A search on 26 December 2026 of GitHub repositories (two queries) and of the DataCite index found no other deposit by the authors. The first look of the census (25 December 2026) also found no copy at Zenodo or Hugging Face; OSF and Harvard Dataverse refused the script.

## 3. What was improved
A Python program (code/run_all.py) reads the workers' sheet as the authors exported it from Qualtrics. It applies the authors' drops (11 rows without a belief answer, so 744 workers remain, as printed), codes the choice of the algorithm from the answer recorded as 2, and computes the share choosing the algorithm in each treatment, the two tests of the text, and Table 4 columns 1 and 5. It replaces Stata with free software. The program prints its checks to out/checks.txt and the three shares, with counts, to out/figure1_shares.csv.

What the spreadsheet step of the authors did. The authors added columns in Excel to the Qualtrics export: a correct-or-not mark for each task answer, the task sums, the payoffs, and a typed treatment code for each row. The main number uses only the choice, the belief answer that decides the drops, and the treatment code. The choice and the belief answer are Qualtrics columns as recorded. The treatment code is constant within each of three blocks of rows, one per session date (21 and 22 April, 3 May, 18 May 2022). Every kept row carries the code of the survey program that was activated last before its session, by the dates inside the survey programs. The three survey programs record the same questions with the same codes, so the answers themselves do not show the treatment. The dates prove it only for the 255 baseline rows: on 21 and 22 April the two other worker surveys did not exist yet. The baseline survey stayed active, so for the rows of 3 May and 18 May the code rests on one survey per session date, which the dates are consistent with but cannot prove. The task sums, recomputed from the answers with the answer key in the authors' own formulas, equal the authors' values for all 744 workers. The other spreadsheet steps (managers' data built with Excel macros, a simulated best choice for each worker) do not enter the main number.

## 4. How it was checked
- Main number: 59.1270 and 46.6667 percent against the printed 59.13 and 46.67; equal at two decimals.
- Two-sided Mann-Whitney test, NoGenderW against BaselineW: p=0.0050 (printed p<0.01). Fisher's exact test, which the authors' code runs: p=0.0058.
- TranspW: 50.63 percent as printed; two-sided Mann-Whitney test against the baseline p=0.380 (printed 0.38) and against NoGenderW p=0.059 (printed 0.06). Fisher's exact test gives 0.417 and 0.069 (not printed).
- The second check found that the first version of these two checks compared Fisher's exact test with 0.42 and 0.07, numbers the paper does not print for these comparisons. They now use the printed Mann-Whitney values. The main number did not move.
- Table 4, column 1: marginal effects 0.125 (0.044) for NoGenderW and 0.040 (0.045) for TranspW, N 744, as printed. Column 5, with all controls: 0.141 (0.043) and 0.054 (0.044), N 743, as printed and as in the authors' Stata output.
- Row by row against the authors' analysis file (matched by the participant's platform identifier): all 744 rows present in both, with the same choice, treatment and task sums.
- In all three survey programs, the answer recorded as 2 is "I want that my hiring decision is taken by artificial intelligence".
- Tests that must fail do fail: swapping the two answer codes, using the transparency treatment in place of the gender-blind one, and changing one answer of the gender-blind group.
- A second run from a clean copy gave identical outputs.
- A second check by a new agent computed the shares and the three printed Mann-Whitney p-values with its own code from the raw sheet and got the same numbers. Two errors planted in a copy of the program (one row's treatment changed, one baseline row dropped) each failed eight checks.

## 5. What it does not do
It does not rebuild the managers' data, whose preparation used Excel macros, nor Tables 2, 3 and 5 or Figures 2 to 4. It does not rebuild the simulated best choice of each worker used for the measure of algorithm aversion. It does not re-derive the treatment code from the survey platform itself: the code is the authors', proven by the dates for the baseline rows and consistent with them for the others. It does not run the authors' Stata code.

## 6. Choices the paper does not state
- Exclusions: the paper says participants who clicked through in under one minute or skipped a main decision were to be excluded; the authors' code drops only missing answers. The code's rule was followed. No kept worker took under one minute, so the shares are the same under both readings.
- Test: the text names a Mann-Whitney test, the authors' code runs Fisher's exact test. Both are reported; both give p<0.01.
- Treatment codes: the README gives 2 for the transparency treatment, the data and the authors' output use 3.
- Belief difference in Table 4 column 5: the authors' code takes the belief about the algorithm minus the belief about managers; the README words it the other way round. The code's definition was followed.
- One baseline row carries the Qualtrics status that marks a preview response, yet has a platform identifier and full answers. The authors keep it, and so does this rebuild. Without it the baseline share would be 46.85 percent.
- Details of every choice: out/choices.tsv.

## 7. How to get the data
The inputs are the authors' replication package at the journal (https://doi.org/10.1287/mnsc.2022.02774, supplemental material). The publisher's page refuses automated downloads; a person can download the package in a browser under the journal's terms. The files used, with their checksums, are listed in inputs/SOURCES.tsv. The repository holds none of the authors' files. The raw sheet holds participants' platform identifiers and network addresses; the program prints none of them.

## 8. How to run it
Python 3.11 with numpy 1.26, pandas 2.2, openpyxl 3.1, scipy 1.13 and statsmodels 0.14. Unzip the package and put its folder replication_package_MS-SPI-22-02774 at improved/inputs/package. From the folder `improved/`, run:

    python3 code/run_all.py inputs
    python3 test/test_must_fail.py inputs

The first command writes out/checks.txt and out/figure1_shares.csv and prints the shares, the tests and the number of failed checks. The program stops with a message if an input is missing.

## 9. Files
- README.md: what this repository is, where to get the authors' materials, how to run it.
- IMPROVEMENT-REPORT.md: this report.
- improved/README.md: a pointer to this report.
- improved/code/run_all.py: the translation and all checks.
- improved/test/test_must_fail.py: tests that must fail.
- improved/out/: checks.txt, figure1_shares.csv (counts and shares by treatment), choices.tsv.
- improved/log/frozen.txt: the note written before any result was computed, with dated additions below it.
- improved/inputs/SOURCES.tsv: each file of the authors that was used, with its address and checksum. None of the authors' files is in this repository: their terms limit the package to verification.
