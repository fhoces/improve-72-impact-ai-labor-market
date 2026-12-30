# Improvement report: AI exposure and the 90:10 wage ratio

| | |
|---|---|
| Study | The Impact of Artificial Intelligence on the Labor Market |
| Authors | Michael Webb, 2020 (first posted 2019) |
| Version used | The version of January 2020, 61 pages (https://www.michaelwebb.co/webb_ai.pdf), the one scored by the census project |
| Census score before | 3 of 6: data files of the author are public, no code |
| Census score after | 4 of 6: the calculation runs and the main numbers do not match; marks "our code", "exposure from the author's processed file", "coefficients taken as printed" |
| Date | 24 December 2026 |
| Done by | Claude Opus 5.6, with two questions to a second Opus 5.6 as adviser (1.33 dollars, not in the cost below) and a second check by another agent of the same model, under the census project's improvement protocol |
| Cost | 6.58 dollars at API list prices: 3.75 for the searches, the code and its checks and 2.83 for the second check and this repository |

## 1. Summary
**The result does not match the paper.** The author published exposure scores by occupation but no code and no wage data. This repository adds code that prepares 2010 wages from public census microdata, redraws Figure 8, and
re-estimates the two wage regressions behind its coefficients. The 90:10 wage ratio falls by 1.4 percent with the software coefficient (paper: 4) and by 5.0 percent with the robot coefficient (paper: 9). The fall is smaller than
the paper's in all 15 readings we ran. The 99:90 ratio falls at both coefficients in our main reading. In the paper it is about level at the first and higher at the second.

## 2. What the authors published
- The author's data page on Notion ("Data for The Impact of Artificial Intelligence on the Labor Market", https://www.notion.so/michaelwebb/Data-for-The-Impact-of-Artificial-Intelligence-on-the-Labor-Market-3b52b281505a48b8be107d11d8d0c363), saved on 20 November 2026: exposure percentiles for 341 occupations with a 2010 labor-supply weight
  (version 0.2, csv and dta), raw scores for 964 O*NET occupations (version 0.1), and a file that links O*NET occupations to census codes. The page warns that the numbers may change.
- The site named in the paper's Appendix A held files for another paper only when it was opened in November 2026.
- No code was found.
- The replication files of Deming (2017), whose version of the occupation classification the paper names, are on Harvard Dataverse (doi:10.7910/DVN/CYPKZH). The site refused an automated request on 24 December 2026.
  They were not opened.

## 3. What was improved
- **Weight and occupation codes** (`code/01`, `code/02`). A formula that gives all 341 values of the author's 2010 labor-supply weight to 8 digits: person weight x hours/35 x weeks/50, without institutions and unpaid family workers.
  The number of weeks for each of the six intervals of the 2010 survey was solved from the same 341 values. 11 census codes that are missing from the author's link file were placed by the weight that each completes.
  The formula fits with ages 16 to 64. It does not fit with the other age ranges tried (17 to 64, 18 to 64, 16 to 65, 18 to 65). The paper describes a sample aged 18 to 65. The fit says who is in the weight of the file, not who is in the wages of the paper.
- **The projection of Figure 8** (`code/03`, `code/06`), with one primary reading and 14 other readings, all listed before any wage was computed.
- **Column 1 and column 2 of Tables 4 and 8** (`code/04`), with 10 other readings, and the projection again with our own two estimates.
- **A check of the exposure file** against the author's raw scores (`code/05`).

| Fall in the 90:10 ratio, percent | Paper | Primary | Lowest and highest of the 14 other readings | With our own coefficients |
|---|---|---|---|---|
| Software coefficient | 4 | 1.4 | 1.1 to 3.2 | 1.3 |
| Robot coefficient | 9 | 5.0 | 3.3 to 7.7 | 4.5 |

| Column 2 | Paper | Primary (weighted) | No weights |
|---|---|---|---|
| Table 8, software: coefficient (error), adjusted R2 | -0.11 (0.01), 0.064 | -0.08 (0.02), 0.381 | -0.10 (0.01), 0.071 |
| Table 4, robots: coefficient (error), adjusted R2 | -0.28 (0.02), 0.094 | -0.26 (0.02), 0.357 | -0.27 (0.02), 0.104 |
| Cells, software and robots | 18,975 and 6,708 | 18,930 and 6,662 | the same |

In both tables our regressions without weights come nearer to the printed numbers than our regressions with the cell weights. We do not know why: the cells and the wages are ours.

## 4. How it was checked
- The match rule is a ruling of the project lead: on the primary reading the fall must round to 4 percent and to 9 percent, both. Neither holds. None of the 14 other readings meets either.
- The two coefficients (0.0011 and 0.0028) are our reading of the paper, not a ruling.
- The choices were frozen before the first run that used a wage (`choices-frozen.md`; 14:33 against 14:34 on 24 December 2026). Later corrections are in `corrections.md`. None changes a number.
- Second check: another agent wrote its own code from the paper and the frozen choices, before it opened this one. It got the same numbers: 1.40 and 5.04 percent, ratios 99:90 of 0.979 and 0.962, coefficients -0.0782 (0.0222) and -0.2644 (0.0185), and
  18,930 and 6,662 cells. It solved the same six week values and placed the same 11 codes. This tests the code, not the choices, which were the same. All outputs were made again from a clean copy and are the same.
- A second program, in R and from the raw extract, gives the same numbers for the two primary readings and for the regressions without weights (18 pairs).
- 20 tests on made-up data pass. Eight of them plant an error or a forgotten rule and check that it is noticed.
- The second check also planted errors in the code itself. One in the weights and one in the percentiles were caught by the tests. Two in the merges were caught only by the comparison with the R program, so three tests were added, which now catch them.
- The author's percentiles can be rebuilt from the raw scores closely, not exactly: correlation 0.999 for AI, 0.995 for software, 0.992 for robots.
- Fell short: in the paper the 99:90 ratio is about 1.00 at the software coefficient and about 1.02 at the robot coefficient (read by eye from Figure 8). Ours is 0.979 and 0.962. It is above 1 only from 0.0039 on. With percentiles weighted by labor supply it is 1.045 and 1.103.

## 5. What it does not do
- It does not compute the exposure scores from patents and job descriptions. It takes them from the author's file.
- It does not show which step makes the difference. The wage preparation is ours. We do not know whether the paper used the same version of the exposure scores as the file (the page calls it version 0.2 and warns that the numbers may change).
- It does not test whether the past effect of software and robots is a good guide to AI.

## 6. Choices the paper does not state
All are in `out/choices.tsv`, with reasons in `choices-frozen.md`. Two of them (rows 19 and 20) were noted after the result. The ones that matter most for the two numbers:
- **Percentiles across occupations, with or without weights.** Primary: without, one observation per occupation. The section on Figure 8 names no weight (PDF p. 45), while other figures name one (PDF pp. 21-22). Against it: Appendix B says that the labor-supply
  weight is used throughout (PDF p. 53). Weighted by labor supply: 1.5 and 7.7 percent.
- **Who enters the wage mean.** Primary: wage and salary workers, ages 16 to 64. The ages are those of the weight in the file. The paper says 18 to 65 and does not mention the self-employed. Ages 18 to 65: 1.3 and 5.7 percent. With the self-employed: 1.8 and 5.6 percent.
- **Mean of wages or mean of logs.** Primary: mean of wages. Mean of logs: 3.0 and 7.6 percent.
- **Weight inside an occupation.** Primary: labor supply. Person weight alone: 2.7 and 7.5 percent.
- **Occupation codes of 2010.** Primary: the author's own file. Another published crosswalk: 3.2 and 5.8 percent.
- **Full-time full-year.** Primary: 35 hours or more and 40 weeks or more. Above 35 and 40: 1.1 and 3.4 percent.
- **The coefficients marked in Figure 8.** The paper does not print them. We take column 2 of Tables 8 and 4, divided by 100 (0.0011 and 0.0028).
- **The 1980 occupation codes.** Dorn's file as it is, chosen by its counts of cells against the paper's, made with no income. The counts are therefore not an independent check. This choice touches the regressions only, not the projection.

## 7. How to get the data
The repository holds no data.
- Census microdata: IPUMS USA (https://usa.ipums.org), free registration. Its terms do not allow the data to be passed on, so each user makes the extract. Samples: 1980 5 percent and ACS 2010. Variables: YEAR, PERWT, AGE, GQ, SEX, RACE, EDUC, EMPSTAT, WORKEDYR, CLASSWKR (with detail), OCC, OCC1990, IND1990,
  INCWAGE, WKSWORK1, WKSWORK2, UHRSWORK. Format csv.
- The author's files: the Notion page named in section 2. Three files: `exposure_by_occ1990dd_lswt2010.csv`, `final_df_out.dta` and the file that links O*NET to occ1990dd, here called `onet_to_occ1990dd.dta`.
- The occupation crosswalks for 1980 and 2010 codes: David Dorn's data page (https://www.ddorn.net/data.htm, files A4 and A8). The copies used here came with the replication package of Autor (2015), openICPSR 113956.

## 8. How to run it
Python 3.11 with pandas 2.2.3, numpy, matplotlib and statsmodels 0.14.6 (tests only). R with data.table, haven and fixest for the second program. From the folder `improved/`. About one minute, about 2 GB of memory.

    export WEBB_DIR=<folder with the author's files>
    export IPUMS_FILE=<the extract, csv.gz>
    export XWALK_DIR=<folder with occ1980_occ1990dd.dta and occ2010_occ1990dd.dta>
    ./run_all.sh

The tests run without any data: `python3 tests/test_improvement.py`.

## 9. Files
Everything is in `improved/`:
- `code/` (steps 1 to 8), `tests/`, `run_all.sh`.
- `choices-frozen.md`, `corrections.md`, and `weight-formulas.md` (the lists of weight formulas, in the order they were tried).
- `out/`: `figure8.csv` and `figure8.png`, `projection.tsv` (all readings of the projection), `projection_own_estimates.tsv`, `tables.csv` (all readings of the regressions), `results.tsv` (the paper beside ours), `checks.txt`, `choices.tsv`,
  `weight_fit.tsv`, `weeks2010.json`, `codes_placed.tsv`, `exposure_check.tsv`, `independent_check.tsv`.

The code writes microdata and tables by occupation to a folder `private/`, which `.gitignore` keeps out. None of the author's files, and no crosswalk, is in this repository.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
