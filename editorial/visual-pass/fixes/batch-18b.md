# Batch 18, round 2 (layout)

Claude already fixed these; keep the edits:
- multiple-testing: "FDR ≤ q holds under independence or specified positive dependence"; zh BY wording; zh card "Bonf：".
- bootstrap: the Uniform[0, θ] hedge in the title, alt text and figcaption; "describes" in the intuition.
- statistical-power zh: 真实变化.

## p-values
1. discrete-null-calibration step 3: bars k=9 and k=10 are about 4 px and 2 px tall. Add a k≥9 bracket label.

## statistical-power
1. discrete-power-nonmonotone: the "target 0.8" label runs across the y-axis line. Anchor it at start, inside the plot.
2. Build "1..80" in the caption from the range bounds.

## multiple-testing
1. The p₅ note shows "0.2" but the caption shows "0.20". Format both the same way.
2. Alt text: add the BY line to the list of thresholds.

## bootstrap
1. exact-27: the basic bracket [0, 5] starts on the y-axis line. Start xlim slightly below 0.
2. exact-27 step 3: label each bracket on the plot (percentile, basic), and give them different colours.
3. uniform-maximum step 3: also highlight b-2 (the atom); zh adds "= 1 − (1 − 1/n)ⁿ" like en.
4. uniform-maximum: the en takeaway (about 380 px) overflows its 366 px box. Shorten it.
5. Format "[1, 2, 6]" in titles and captions from x_data.
