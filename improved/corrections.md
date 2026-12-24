# Corrections after the choices were frozen
1. (Thu Dec 24 14:34:42 PST 2026) A wrong count in words, no number changes. `choices-frozen.md` says that 15 census codes are missing from the author's link file and were placed. It is 11 codes placed. The other 4 (9800 to 9830)
   are the armed forces, which are in no occupation of the author's file and stay out. `weight-formulas.md` says 15 as well.
2. (Thu Dec 24 14:37:57 PST 2026) The match rule, no number changes. The project lead ruled on 24 December 2026 that both must round: on the primary reading the fall must round to 4 percent at the software coefficient and to
   9 percent at the robot coefficient. If either misses, it is not a match. This is the rule already frozen in `choices-frozen.md`. The ruling reached the build after its first runs with a wage (14:34:42). The two coefficients
   (0.0011 and 0.0028) have no ruling. They are our reading, frozen before the first run with a wage.
3. (Thu Dec 24 15:08:03 PST 2026) Second check, no number changes. The count of 15 corrected to 11 in `out/choices.tsv` and in a label of `out/weight_fit.tsv`. In `out/choices.tsv`, row 1 now says that the fit of the weight does not settle who enters the wage mean,
   and rows 19 and 20 were added after the result: two points that the code decides and the frozen list does not name. Three tests were added, because the tests on made-up data did not notice an error planted in a merge.
