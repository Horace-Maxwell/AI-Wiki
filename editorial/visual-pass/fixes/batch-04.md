# Batch 4: fixes from the independent check

The kit now also warns about text smaller than 13, labels that show English on the Chinese page (use bi()), and titles too long for one line. Clear every `LAYOUT` line in your topics.

General rules:
- **No new claims.** A caption, label or alt may not say anything the article does not say, and it must keep the article's hedges and conditions ("in spectral norm", "in exact arithmetic", "in this example").
- **Toy values.** Any value not in the article (for example a λ you chose) gets "toy value, not from the article" in the caption and the alt.
- **Colour roles.** Inputs are BLUE, outputs and results TEAL, the caption's focus YELLOW, everything else GREY. Do not recolour an element unless the caption says why.
- **Intuition rewrites** keep every claim and every step of an argument, including a sentence that makes a strict inequality strict. Do not add comparisons the original does not make.

## spectral-theorem
1. Step-5 caption: Q can be a reflection. Write "resolve into the eigenaxes, scale each by λᵢ, recombine" (zh "分解到特征轴，各自乘以 λᵢ，再合成").
2. Step 1: reveal the card rows one step at a time, and make q₁ and q₂ yellow.
3. `lax`, `t-max` and `t-min` must be at least size 13. Move `t-min` down so the yellow dot does not touch it. Translate the axis label "angle φ (°)" with bi().
4. Restore in the intuition (en and zh): "This is stronger than saying that some eigenvectors exist". Replace "a skewed coordinate frame" with "a frame not aligned with the eigenvectors".

## svd
1. Change the labels "σ₁u₁=4" and "σ₂u₂=2" to "‖σ₁u₁‖=4" and "‖σ₂u₂‖=2", at size 13. Set `hr` to size 13.
2. Colours: v₁ and v₂ BLUE, σ₁u₁ and σ₂u₂ TEAL. No recolouring that the caption does not explain.
3. `et-1`: show the error readably ("Frobenius error² = 4"), not "_F", at size 13. In zh include "= σ₂". Translate "A (rank 2)" with bi() ("A（秩 2）").
4. rank-one-truncation: keep the mE boxes neutral until step 3. Change "IS the error" to "is exactly the error". Write "best rank-1 approximation (in spectral norm)" in the caption and figcaption.
5. Intuition (en and zh): restore "an ellipse in a plane". Replace the added "Unlike eigendecomposition…" with "This applies to every real rectangular matrix…".

## pseudoinverse
1. In `placement.json`, use an after_text that exists: "Here that gives $x_1=x_2=1.3$" / "在这个例子里，它给出 $x_1=x_2=1.3$". Copy it from the current intuition files.
2. Shorten the title, e.g. "Pseudoinverse: shortest least-squares solution".
3. λ = 10⁻⁶ is a toy value. Say so in the caption and the alt, and display it as 10⁻⁶, not 1e-06.
4. Remove claims the article does not make: "Exact A⁺ is discontinuous at σ = 0", "必须". Use "Tiny σ amplifies noise; truncation or ridge trades fit for stability" / "可截断或正则化". Change "huge steps" to "large coefficients".
5. Draw the bar for 0 as a zero-width tick, and label the bars "not to scale" if they are not.
6. Translate "(damped)" with bi() ("（被抑制）"). The ridge bar is TEAL, not BLUE. Raise `l-alt`, `ca`, `cs`, `hdr` and `f1` to size 13, and give `f1` light text.
7. Intuition: drop "noisy", and drop one of the two "根本" in zh.

## positive-definite
1. Intuition (en and zh): restore the strictness argument ("If the second square is zero, then x₂ = 0…"), the original wording "a quadratic penalty must distinguish every nonzero error", and "These applications use the same matrix property for different purposes."
2. Remove the claim the article does not make, "Positive entries ≠ positive definite". Use "Definite: > 0; semidefinite: touches 0; indefinite: < 0".
3. Use the article's direction (1, −1)/√2 (φ = −45°). Put `lcrit` next to the arrow tip.
4. Raise `t-pd`, `t-psd`, `t-ind`, `lcrit` and `bar-t` to size 13. Move the legend inward or stack it. Translate all of these with bi().
5. Draw the PSD curve GREY, not BLUE.
6. Cholesky step 4: show the indefinite matrix (cells 1, 2, 2, 1), L₀₀ = 1 and L₁₀ = 2, and make the failing L₁₁ cell yellow/red with "√(−3)".
7. In the title, add "(exact arithmetic)", the article's caveat.
