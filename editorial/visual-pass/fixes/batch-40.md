# Batch 35 round 1

Claude has already fixed these. Keep the edits exactly:
- **pca**
  - step 4 says "for an ordinary held-out evaluation" (zh 普通留出评测时);
  - zh bar no longer has （针对所选几何）;
  - figcaption reads "puts … around the origin";
  - zh intuition 较小.
- **kernel-pca**
  - zh intuition 可能说明不同的事;
  - title reads "rank 0";
  - ties step 4 adds "full tied space retained";
  - zh card adds the ratio;
  - zh figcaption reads 分出两个不同模式.
- **ica:** the diagonal step 4 no longer mentions global optimality.
- **nmf**
  - "multiplicative updates can keep it at zero" (zh 可能使它停在零);
  - "KKT stationarity does not imply optimality";
  - zh 损失;
  - zh "（达上限）".

## pca
1. In centered-projection, x and y use different scales (24.2 vs 17.9 px/unit), so the perpendicular residuals look slanted. Use equal scales.
2. `r5` "Fit PCA on train only" appears in step 3 but is announced in step 4. Show it in step 4.
3. In step 2, the dashed `pc2` appears with no mention. Mention it in the caption or show it later.
4. `r1` "PC1: 100/101 (99.0%)" should read "(99.01%)". Compute it.

## kernel-pca
1. In step 1, the parabola appears without a caption. Name it in the step-1 caption.

## ica
1. The whitening scene uses unequal scales (40 vs 29.6 px/unit), so w₁ and w₂ do not look perpendicular, though the caption says "orthogonal". Use equal scales.
2. The stage renders "direction-change" and "8-point" with a minus sign (−) in place of the hyphen. Write "direction change test" and "eight-point".

## nmf
1. The curve runs through the "opt ε=1" / "最优 ε=1" label. Move the label.
