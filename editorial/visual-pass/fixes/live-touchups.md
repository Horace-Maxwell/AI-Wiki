# Touch-ups to live topics (publish with the next batch, after a checker confirms them)

The measured-width lint found four labels in published scenes crossed by a line or another label. Claude moved them:
- inner-products, dot-vs-cosine: label v=−x moved off the y-axis and the vector.
- linear-transformations, kernel-and-image: the kernel labels moved to just right of the x₁ = 0 axis, where the area is empty.
- positive-definite, definiteness-directions: label (1,−1)/√2 placed just below and right of its arrow tip, clear of both panels' axes and ticks.
- quadratic-forms, bowl-vs-saddle: label 135° moved above the unit circle.

A checker confirmed inner-products and quadratic-forms. Its notes on the other two were addressed as above, and the renders were checked.

## Subscripts (kit and player change)
Labels and captions wrote subscripts as raw text (σ_max, x_k, J_f). The kit now turns them into real subscript characters where Unicode has them (σₘₐₓ, xₖ). For the rest (J_f, vec_F, p_N, S_{tλ}), the static SVG uses a smaller tspan shifted down, the player does the same, and step captions and figure captions use <sub>. Live topics affected: hessian, hopfield-networks and jacobian (scene text), plus hessian and jacobian (figure captions). Checked in the dev server on the jacobian page. When publishing, regenerate the figure captions of hessian and jacobian from main's text with html_subscripts; do not re-apply the whole package.
