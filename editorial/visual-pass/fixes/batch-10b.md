# Batch 10, round 2

I fixed the wording myself: numerical-stability step 4, the conditioning step 4 and bar text (the |λ| shortcut "works for real symmetric invertible matrices, not in general"), and the floating-point zh title.

## constrained-optimization
1. simplex-projection-vs-clip: zero values (bn-2, bp-2) are drawn as 2 px bars below the 0 line, so they look slightly negative. Draw a marker on the zero line instead.
2. Label the x ticks x₁, x₂, x₃ (the other scene uses these names), not 0, 1, 2.

## numerical-stability
1. forward-vs-backward-error: the ref-l label floats in the middle of the plot. Fold it into the y-axis label, e.g. "log₁₀ error vs 80-digit ref" (zh to match).

## floating-point
1. binary64-spacing-and-ties, step 4: mid-d/mid-t turn grey and the snap arrow turns teal, and no caption says why. Keep their colours, or name the change in the caption.
2. In the final frame, the mid-l tick under the grey dot is still yellow. Recolour it with mid-d.
3. The label "tie → even (1.0)" sits about 54 px from its arrow. Move it next to the arrow (y ≈ 128).
