- artificial-neuron: "bias" and "preactivation" hard → weight and starting offset explained
- perceptron: "nudges the weight to 2, scores -2 and 2" did not explain the offset update → points at -1 and 1, shifted toward each unclear example
- multilayer-perceptron: "hidden bending units", "affine"/"matrix" jargon → two switches, two helper units
- universal-approximation: "continuous function on a closed box", "supremum", "dense" unreadable → curve without jumps, copied with straight sticks
- activation-functions: "opposite-corner pairs", "weight tables collapse", "subgradient" jargon → two switches with a bend
- sigmoid-tanh: interval notation "(0, 1)", "gates", "deep chains" → in words
- relu: "bias -1", "crosses zero by step 4" unreadable; words used 梯度 → a unit stuck at -1 and freed by a small slope
- gelu-silu: "not monotone", "CDF", "standard normal random variable" unexplained → plain meanings
- softmax: why used "logits"-style wording "shifted scores to prevent overflow" → plain; word meanings leaned on other hard words → plainer
- forward-pass: "features", "broadcast", "3-by-2 table", "transpose" jargon → three fruits, two numbers each, two scores; word meanings leaned on other hard words → plainer
- backpropagation: "chain rule", "intermediate value feeds 2 branches", "scalar loss" jargon → one number used in two places
- gradient-checking: "analytic gradients", "custom backward pass" jargon → code says 6, nudging says 3
- loss-functions: "negative log losses", "accuracy cutoff" hard → right answer yes, 60% and 90%
- binary-cross-entropy: "class reweighting", "optimum", "raw scores" hard → 1 spam email in 4
- mean-squared-error: "conditional mean" hard, example wording abstract → three trips of 2, 2 and 8 minutes
- initialization: "incoming weights, outgoing weights (0.2)" hard → two units as twins
- xavier-initialization: "weight spread", "squared spread 1/4", "variance multipliers" unreadable → 2 in, 6 out, signal sizes
- he-initialization: "squared spread 1 (which is 2/2)", "mean square", "positive mean 0.5" unreadable → two inputs of -1 or 1, average squared output stays 1
- vanishing-gradients: "centered S-curve layers, peak slope, weight 2" and "normalization" jargon → twenty halvings
- exploding-gradients: "state", "eigenvalue", "clipped" jargon → multiply 1.5 eight times, one step overshoots
Checked 20 topics, changed 20. AI check, not a human review.

## Second read
- perceptron: said the rule always shifts towards the example (wrong for a "no" point) → it adjusts so the example comes out more right
- universal-approximation: the gaps 1/16 and 1/64 hold only for one curve, which was not named → "a number times itself", stick ends on the curve
- sigmoid-tanh: awkward Chinese "-40 等远处" → "-40 这样远的地方"
- exploding-gradients: the slope 3,503 could not be worked out, the input, goal and error were missing → all three stated
Second read of 20 topics, changed 4. AI check, not a human review.

## By hand

- backpropagation: example (and definition where it was abstract) rewritten as an everyday scene.
- perceptron: example (and definition where it was abstract) rewritten as an everyday scene.

AI edit, not a human review.
