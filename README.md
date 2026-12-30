# Improvement of "The Impact of Artificial Intelligence on the Labor Market" (Michael Webb)

Version of January 2020.

**The result does not match the paper.** The paper projects that AI lowers the 90:10 wage ratio by 4 percent with the coefficient estimated for software and by 9 percent with the one estimated for robots. The code here gives 1.4 and 5.0 percent.
Under the rule fixed in advance both numbers had to round to the printed ones.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: code, written from the paper, for the projection of Figure 8 and for columns 1 and 2 of Tables 4 and 8. It starts from public census
microdata and the author's published exposure scores. Everything is in `improved/`. It holds none of the author's files and no data.

## Where to get the original materials

- **The paper**: https://www.michaelwebb.co/webb_ai.pdf. No code was found for it.
- **The author's exposure scores** (free): the page "Data for The Impact of Artificial Intelligence on the Labor Market",
  https://www.notion.so/michaelwebb/Data-for-The-Impact-of-Artificial-Intelligence-on-the-Labor-Market-3b52b281505a48b8be107d11d8d0c363. Three files are needed. Their names are in section 7 of the report.
- **Census microdata**: IPUMS USA, https://usa.ipums.org, free registration. Samples: 1980 5 percent and ACS 2010. The variables are in section 7 of the report.
- **Occupation crosswalks** for the 1980 and 2010 census codes: David Dorn's data page, https://www.ddorn.net/data.htm (files A4 and A8).

## Running

Python 3.11 with pandas, numpy, matplotlib and statsmodels; R with data.table, haven and fixest. From `improved/`:

    python3 tests/test_improvement.py                    # made-up data, no download needed
    export WEBB_DIR=<folder with the author's files>
    export IPUMS_FILE=<the extract, csv.gz>
    export XWALK_DIR=<folder with occ1980_occ1990dd.dta and occ2010_occ1990dd.dta>
    ./run_all.sh                                         # everything, about one minute

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
