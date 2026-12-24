#!/bin/bash
# One command for everything. Set first (see the report, section 8):
#   WEBB_DIR    folder with the author's files (exposure_by_occ1990dd_lswt2010.csv, onet_to_occ1990dd.dta, final_df_out.dta)
#   IPUMS_FILE  the IPUMS USA extract, csv.gz (1980 5 percent sample and 2010 ACS)
#   XWALK_DIR   folder with occ1980_occ1990dd.dta and occ2010_occ1990dd.dta
# Results go to out/ (OUT_DIR), microdata and tables by occupation to private/ (PRIVATE_DIR), which is never published.
set -euo pipefail
cd "$(dirname "$0")"
: "${WEBB_DIR:?}" "${IPUMS_FILE:?}" "${XWALK_DIR:?}"
export WEBB_DIR IPUMS_FILE XWALK_DIR OUT_DIR="${OUT_DIR:-$PWD/out}" PRIVATE_DIR="${PRIVATE_DIR:-$PWD/private}"
mkdir -p "$OUT_DIR" "$PRIVATE_DIR"
python3 tests/test_improvement.py
python3 code/01_reduce.py > "$PRIVATE_DIR/reduce.log"
for s in 02_weight_crosswalk 03_figure8 04_regressions 05_exposure_percentiles 06_figure; do echo "== $s"; python3 code/$s.py; done
echo "== 07_independent_check"; Rscript code/07_independent_check.R
echo "== 08_results_and_checks"; python3 code/08_results_and_checks.py
