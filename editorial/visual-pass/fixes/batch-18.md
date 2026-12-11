# Batch 18, round 1

Interpretations passed overall. Claude already fixed these; keep the edits:
- p-values: the step-4 caption now says "a tail probability under H₀", and "observing 8 does not reject";
- statistical-power: "under the stated model" and "a particular genuine change";
- multiple-testing: Holm's "next threshold", and that the FDR ≤ q guarantee needs independence or PRDS;
- bootstrap:
  - the resample mean is now m*, keeping M* for the maximum;
  - B approximates the bootstrap distribution under F_n;
  - the atom is at M* = M;
  - no 反射.

The general rule applies: format every number on stage from computed values.

## p-values
1. The highlighted bars at k = 0, 1, 9, 10 are about 2 px tall. Add a tick marker or label over them.
2. Placement: move tail-vs-point after the "two-sided definition" paragraph (en and zh).
3. Calibration step 1: bars 9 and 10 are teal before any caption mentions rejection. Keep them neutral until the step that names them.

## statistical-power
1. The discrete-power x-axis spaces n = 10, 16, 18, 20, 40 evenly. Label it as categories, or add a break mark before 40.

## multiple-testing
1. Format "0.001, 0.012, 0.018, 0.04, and 0.20", "α/4 = 0.0125", "rank 3", "rank 4 passes 0.04 ≤ 0.04" and "1 − 0.95²⁰" from p_raw, holm_pts and alpha.
2. Step 4 names the BY threshold, but no BY line is drawn. Draw k·q/(5·H₅).
3. fwer step 3: the Bonferroni claim needs "valid p-values". Use one precision for 0.642 (plot label) and 0.6415 (card).

## bootstrap
1. exact-27: the basic-interval line at y ≈ 0.215 cuts through the top of the 6/27 bar. Raise both brackets.
2. uniform-maximum step 1 treats [1, 2, 6] as Uniform draws, which the article does not say. Add "if these were Uniform[0, θ] draws" (zh to match).

