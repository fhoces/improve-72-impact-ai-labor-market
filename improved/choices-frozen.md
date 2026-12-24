Note for the reader. This is the list of choices as it was frozen on 24 December 2026, 14:33, before the first run with a wage (14:34). In this copy only this note is new and references to lines of our
text of the paper were turned into pages. The sha256 of the original file is caacce940ec4bae0032993b13e9d23d19cbc80fbbf725d639ac7b779d91c574a. What was wrong in it is in `corrections.md`.

# Choices for the projection (tier 1) and the two wage regressions (tier 2).

Pages cited are pages of the paper's PDF. No wage has been computed when this is written. The adviser (Opus) read the draft; its points are marked (A).

Written Thu Dec 24 14:33:43 PST 2026

## Settled by codes and weights alone
The labor-supply weight. The author's exposure file carries `lswt2010`, the 2010 labor-supply weight for 341 occupations. This recipe
reproduces all 341 values to 8 digits: ACS 2010; ages 16 to 64; worked in the previous year; institutions left out (GQ 3); unpaid family workers left
out (CLASSWKRD 29); weight = PERWT x usual hours / 35 x weeks / 50, no cap; weeks for the six intervals = 7.95764564, 21.08083960, 32.94103234,
42.28228743, 48.17209273, 51.82764046 (the six numbers were solved from the 341 values, 335 values more than needed).
The occupations. 2010: the census codes in the author's own O*NET file (476 codes), plus the 15 codes that file does not carry, each assigned to
the one occupation whose weight it completes exactly. The other crosswalk at hand (file for 2010 codes from another author's package) differs on 35 codes
and misses 16 of the 341 occupations. 1980: the crosswalk of Dorn (2009) for 1980 codes. It reaches 326 of the 341 occupations. For 14 of the 15 others, the 1980
census has a code with the same number and title, which Dorn's file sends to a neighbour (for example 856, industrial truck operators, to 804).
Primary for 1980: Dorn's file as it is. The adviser preferred the 14 codes kept apart, since the paper names the version "extended by Deming (2017)" (PDF p. 13).
Counts of cells with a full-time full-year wage and salary worker, made with no income, decided it: Dorn's file 36,328 and 14,129 cells in 1980 and 18,932 and 6,663 in both years; codes
kept apart 37,219, 14,487, 19,501 and 6,884; the paper 36,070, 14,065, 18,975 and 6,708. So these counts are no longer an independent check of ours.
Deming's own files (Harvard Dataverse, doi 10.7910/DVN/CYPKZH) refused the script and were not opened.

## Tier 1, the one primary reading
1. Persons: the sample that reproduces lswt2010 (ages 16 to 64). This overrides PDF pp. 13 and 53, which say 18 to 65. The exact fit proves the
   sample of the weight, not that of the wage (A).
2. Wage earners: wage and salary workers only (CLASSWKR 2), INCWAGE above 0. Self-employed left out: the paper does not mention them. The code
   the paper says it modified (Acemoglu and Autor 2011, census cleaners, opened for this) flags an "earnings sample" without the self-employed, zero hours, zero weeks and zero earnings.
   The paper's phrase "full earnings sample" is read as that flag. Nothing can be done about allocated or
   top-coded wages (the extract has no flags); the winsorizing covers the top codes. The 1980 top code
   (75,000) is multiplied by 1.5 as in that code.
3. Weekly wage = INCWAGE / weeks, with the weeks above for 2010.
4. Full-time full-year = usual hours 35 or more and weeks 40 or more (interval codes 4 to 6). Line 2150 prints "more than 35 hrs/week and 40 wks/year".
   The Acemoglu and Autor code drops hours below 35 and weeks below 40, and the author's weight divides hours by 35.
5. Winsorizing: weekly wages below the 1st and above the 99th percentile set to it, percentiles over the earnings sample of the year, full-time or not
   (PDF p. 53), weighted by PERWT as in that code.
6. Occupation wage = mean of weekly wages (not of logs), weighted by the labor-supply weight, over full-time full-year workers.
7. Percentiles across occupations: one observation per occupation, not weighted (PDF p. 45: "the percentiles of the distribution of average
   wages across occupations"). Against it: PDF p. 53, "The weighting variable throughout is the labor-supply weight" (A). For it: PDF pp. 21-22 name the weight where the paper
   uses weighted percentiles, and this passage names none. Definition of Stata's _pctile: the value at which the cumulated share passes p, the mean of two values at a tie.
8. Exposure = pct_ai, 1 to 100. The 3 occupations with no score are left out. An occupation with no wage is left out.
9. Coefficients 0.0011 (software) and 0.0028 (robots): column 2 of Tables 8 and 4 divided by 100. Our reading.
10. New wage = mean wage x exp(-b x pct_ai). Ratios 90:10 and 99:90 over their value at b = 0. b from 0 to 0.005.
Rule: the fall in the 90:10 ratio must round to 4 percent at 0.0011 and to 9 percent at 0.0028. Both. Our reading.

## Tier 1 variants, to run and record, never to choose from
percentiles weighted by lswt2010; linear interpolation; hours above 35 and weeks above 40 (interval 4 of 2010 stays, its value is 42.28); the same with intervals 5 and 6 only (48 weeks or more);
self-employed with a wage included; mean of logs; winsorizing inside the full-time full-year sample; winsorizing the hourly wage, then times hours (as in the Acemoglu and Autor code); occupation means weighted by
PERWT alone; occupation wage as the mean of its industry cells, weighted by each cell's labor supply (A); wages of all workers, not only full-time full-year; ages 18 to 65; the other 2010 crosswalk; the 3 occupations kept with no change in wage.

## Tier 2, the one primary reading
11. Cells: occ1990dd by IND1990, no harmonizing of industry codes; a cell counts when it has a full-time full-year wage in 1980 and in 2010 and a score.
    Industries with no code in one of the years drop out. Armed forces and "not applicable" left out. Manufacturing = IND1990 100 to 392.
12. 1980: same sample and rules, WKSWORK1 as given.
13. Outcome = 100 x (log of the 2010 cell mean - log of the 1980 cell mean; means weighted by the labor-supply weight), as in the notes of Figures 4 and 6 ("log difference in a cell's mean
    FTFY weekly wage"), winsorized at the 1st and 99th percentile over the cells of that regression, not weighted. Price level only moves the constant.
14. Regressor: pct_software (all industries), pct_robot (manufacturing), as in the file. Industry fixed effects (column 2); none (column 1).
15. Weights: total labor-supply weight of the cell (all workers), mean of 1980 and 2010, in both tables. Table 8's notes say so. Table 4's notes are silent, and
    PDF p. 32 says the only difference between the two is the sector.
16. Standard errors clustered by industry, usual small-sample factor, fixed effects nested in the clusters not counted. Adjusted R2 counts the fixed effects.
## Tier 2 variants
no weights; Dorn's 1980 file with the 14 codes above kept apart; hours above 35 and weeks above 40; self-employed included; mean of logs; winsorizing of wages inside
full-time full-year; winsorizing the hourly wage; ages 18 to 65; the other 2010 crosswalk; outcome winsorized over all cells before manufacturing is selected.

## Seen before this was written
The paper's numbers; the author's file (exposure and lswt2010); a reading by eye of Figure 8 (0.957 at 0.0011, 0.907 at 0.0028; earlier note of the census project).
The income of the first two persons of the extract, printed with the header. The counts of cells above, with no income in them. No wage by occupation, no ratio, no coefficient.
