- gradient-accumulation: "weight mass", "microbatch means", "additive error" → importance of groups, plain weighting
- activation-checkpointing: "boundary layer outputs", "logical slots" → in-between results held at once
- curriculum-learning: "steeper" unexplained → stronger second example
- label-smoothing: "one-hot", "calibrated" → all-or-nothing answers, percentages may not match real life
- mixup: example had no real things → cat and dog photos
- cutmix: "supervision" → answer matched to the picture
- sam-optimization: "first-order approximation", circle of radius → peek 0.2 uphill; only an estimate
- loss-landscapes: did not say which number gets +0.1 → the second; why in plain words
- neural-tangent-kernel: "linearized", "coupling table", "feature learning" → simplified straight-line copy
- neural-architecture-search: said 6 networks of widths without the two activations; "seeds" → 3 sizes x 2 ways of bending, each trained twice
- efficient-architectures: "spatial filtering", "channel mixing", "separable block" → plain description
- mixture-of-experts: "top-1 sparse gating" → a chooser allowed to pick one
- state-space-models: "fixed filter" → one fixed pattern of weights; error is "up to" 0.38
- mamba: "prefix-scan tree" → the work can still run in parallel
- graph-neural-networks: "node features" → dots joined by lines
- graph-convolutions: "self-loops" unexplained; link counts 2,3,2 only work with self-links → said so
- graph-attention: "keys", "bend inside the score", "head" → values, first and revised design
Checked 20 topics, changed 17. AI check, not a human review.

## Second read
- gradient-accumulation: "microbatches", "slopes while keeping weights frozen" and "importance adds up to" → class average from 3 groups
- activation-checkpointing: "16-layer chain", "rebuilding blocks" and 32 forward runs → a 16-step sum on a small page
- curriculum-learning: "weight", "target set" and "equal-budget baseline" → a dial and 12 turns
- label-smoothing: "(0, 1, 0)" written as code and score gaps of 4.7 → cat, dog, bird out of 100
- mixup: meanings "convex blend" and "vicinal risk" full of maths words → plain wording
- cutmix: "clips down", "7/16 to 9/16" → a 9-square patch of which only 4 squares land
- sam-optimization: points (1, 1) and (0.95, 0.46) → a walker who peeks uphill before each step
- loss-landscapes: "(1, 1) and (10, 0.1)" with errors 0.005 and 0.5 → the second number nudged and the answer doubling
- double-descent: "capacity", "visible features" and "noise amplification" → clues learned from 12 messy examples
- neural-tangent-kernel: "straight-line copy" and a table "changes by 0.37" → 3 facts and how learning one nudges the others
- lottery-ticket: "subnetwork", "rewind", "mask" and 4000-step figures → 8 links cut to 4
- neural-architecture-search: "search variables", "declared space" and "ways of bending" → a computer trying listed designs
- efficient-architectures: "input channels", "latency" and "operations" → sums on a tiny picture
- mixture-of-experts: "sub-models", "gating network", "18 weights" and input "(1, -1)" → experts and a chooser
- expert-routing: "fixed buffer limits", "Expert 0" and "bypass" → seats at 3 experts
- state-space-models: "2-number memory", "all-at-once method" and errors of 0.38 → a bill added page by page
- mamba: "state-space layer" and eight decimals for retention and memory → a small notebook that skips "um"
- graph-neural-networks: "6-node ring", "message passing" and "summary" → children holding hands
- graph-convolutions: values "1, 0, 0 and 2" and settling at 0.29, 0.35 → three friends in a line and one alone
- graph-attention: "node features" and "first design" → dots choosing whom to listen to

Second read of 20 topics, changed 20. AI check, not a human review.

## Last pass

- graph-attention: said the first version always ranks +1 higher (depends on what was learned) -> stated as a supposition
- graph-convolutions: said the 3 in line drift to alike values; the article shows the middle stays higher -> says so; why and over-smoothing adjusted
- gradient-accumulation: equal say for group averages is not always wrong -> "can get it wrong"

Read 20 topics, corrected 3. AI check, not a human review.
