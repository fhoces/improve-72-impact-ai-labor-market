# AI exposure and the 90:10 wage ratio: code written from the paper

Code for Figure 8 and for columns 1 and 2 of Tables 4 and 8 of "The Impact of Artificial Intelligence on the Labor Market" (Michael Webb, January 2020). It is not the author's work.
**The main result does not match**: the 90:10 ratio falls by 1.4 and 5.0 percent, against 4 and 9 in the paper. The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

Set `WEBB_DIR`, `IPUMS_FILE` and `XWALK_DIR` (section 8 of the report), then `./run_all.sh`. The steps:

- `code/01_reduce.py`: reads the census extract once and keeps persons aged 16 to 65. Income goes to a separate file.
- `code/02_weight_crosswalk.py`: the 2010 labor-supply weight against the author's, with no income read.
- `code/03_figure8.py` and `code/06_figure.py`: the projection, one primary reading and 14 others, and the figure.
- `code/04_regressions.py`: the wage regressions, one primary reading and 10 others.
- `code/05_exposure_percentiles.py`: the exposure percentiles against the author's raw scores.
- `code/07_independent_check.R`: the primary numbers again, in R, from the raw extract.
- `code/08_results_and_checks.py`: the paper beside ours.
- `tests/test_improvement.py`: tests on made-up data.

Microdata and tables by occupation are written to `private/`. Do not publish that folder.
