# Formulas for the labor-supply weight, listed before any fit was computed (Thu Dec 24 14:27:06 PST 2026)
weight = person weight x fraction of full-time work. No wage has been computed.
- hours part: min(h/35,1); min(h/40,1); h/35; h/40; full-time dummy half (1 if h>=35, else 0.5)
- weeks part: none; w/52; w/50; w/50 capped at 1; w/48 capped at 1; w/40 capped at 1
- weeks for the six intervals of 2010: midpoints (7, 20, 33, 43.5, 48.5, 51); interval means of 1980 among workers aged 18 to 65; the
  means often used for the census of 2000 (7.4, 21.3, 33.1, 42.4, 48.2, 51.9: written from memory)
- who: worked last year; employed at the interview; both. All persons, or without group quarters (codes 3 and 4)
- crosswalk: the author's own O*NET file (census code to occ1990dd); the file for 2010 codes of another author's package
Measure of fit: spread (standard deviation of the log ratio to lswt2010 across occupations), correlation, sum against 152.7 million.

Second list, written after the first fit and before any wage (Thu Dec 24 14:27:32 PST 2026). The first list gave hours/35 x weeks/50, no cap, worked last
year, author's crosswalk as closest (typical gap 0.5 percent). Next: solve for the six week values by least squares on lswt2010 (a pure
diagnosis of the codes and weights), with the persons split by group quarters, class of worker and work status.

Third list (Thu Dec 24 14:27:46 PST 2026), still before any wage: the solve pointed to ages 18 to 64 (typical gap 0.02 percent) and weeks near 7.4, 21.3, 33.1,
42.4, 48.2, 51.9. Next: ages 18 to 64 or 16 to 64 with the three week sets, and the 15 codes the author's file does not carry, taken from the other crosswalk.

Fourth list (Thu Dec 24 14:28:18 PST 2026), still before any wage: ages 18 to 64 without persons in institutions gives a typical gap of 0.03 percent. Next:
also without unpaid family workers (CLASSWKRD 29); without the armed forces; limits on hours.

Fifth list (Thu Dec 24 14:28:40 PST 2026), still before any wage: the gaps left are all in occupations with many teenagers, so ages 16 to 64. The FTE of each of the
15 census codes missing from the author's O*NET file fills the gap of exactly one occupation of the author's exposure file. Next: 16 to 64, no
institutions, with and without unpaid family workers, the 15 codes assigned by that comparison.

Counts of cells without any wage (Thu Dec 24 14:32:48 PST 2026): the paper's employment tables (Table 5: 14,065 cells in manufacturing; Table 9: 36,070 in all industries; 82 manufacturing
industries) need codes only. Used to compare the 1980 crosswalk as it is against the one with 14 codes kept apart.

Second count without any income (Thu Dec 24 14:33:11 PST 2026). Cells with a full-time full-year worker: in 1980 (against 36,070 and 14,065, since columns 4 and 5 of Tables 5
and 9 need a 1980 wage and keep the same count) and in both years (against 18,975 and 6,708). List fixed before the count: self-employed in or out; 35 and 40 or more, or above; the two 1980
crosswalks; ages 16 to 64 or 18 to 65. This uses the paper's counts of cells to read its sample, so they are no longer independent checks.
