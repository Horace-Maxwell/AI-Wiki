- reward-modeling: why used "guide policy updates", "flawed proxy" → plain
- dpo: "dispreferred", "reference model", "normalization", "partition function" unexplained → plain
- constitutional-ai: four replies but only two described; "harmlessness feedback" → two replies to 2 + 2
- rlai-feedback: "policy", "distilled into a reward model" unexplained → plain
- self-consistency: "normalizing", "raw text" unclear; Chinese said voting amplifies shared errors, English did not → same claim
- tree-of-thoughts: dead-end example compressed, "narrow beam" jargon → steps spelled out
- process-supervision: "6 then 10" left the steps unclear → both lines written out
- verifiable-rewards: "policy", "reinforcement learning" jargon in what and why → model, training
- in-context-learning: "hidden line rule gives 0 -> 1", "slope", "prior/posterior" hard → straight line said in words
- prompt-engineering: "output contract", "overfit" and Chinese 输出合同 → answer format, lucky winner
- few-shot-prompting: "recency-sensitive" unexplained; Chinese third word did not match English → 上下文校准
- structured-output: JSON never explained; "cross-field math" → plain
- llm-calibration: "rescaling with temperature", "bin confidence" jargon → one setting, group by group
- llm-distillation: "copy its first bit", "forward/reverse KL" unreadable → second digit matching the first
- model-merging: "two-unit networks swap hidden units", "aligned coordinates" jargon → parts listed in opposite order
- reasoning-evaluation: "failure slices", "template robustness" jargon in why → plain
- llm-limitations: "hidden bits", "task shifts", "finite context" jargon → two hidden coins
Checked 20 topics, changed 17. AI check, not a human review.

## Second read
- reward-modeling: "numeric score", "candidate output", "pairwise preference comparisons" and "odds" → scores from which of two answers people liked
- dpo: "measures changes against the starting model", "policy" and "partition function" meanings → plain wording
- constitutional-ai: "critiquing", "supervised training" and "preference model" → criticise, rewrite, practice material, scorer
- rlai-feedback: "order bias" and "style bias" → judge in both orders; love of flowery words stays
- chain-of-thought: "window into internal computation" and "answer marginal" → the steps may not show how it got there
- self-consistency: "samples reasoning paths", "extracts" and "favored" → solve it several times and take the commonest answer
- tree-of-thoughts: "search over partial solutions" and "linear chain" → try several next steps, go back when stuck
- test-time-compute: "extra compute", "verification" and "budgeted by difficulty" → more work while answering
- process-supervision: "valid or invalid", "traces" and "censoring" → each step marked right or wrong
- verifiable-rewards: "6 * 4" written as code and "specification gap" meaning → "6 times 4", a forgotten rule
- in-context-learning: "stored weights", "internal values" and a line's steepness → a number rule with an equal step
- prompt-engineering: "truly 50% accurate", "validation" and 89% → half right in the long run, about 7 of 8 by luck
- few-shot-prompting: "demonstrations", "label balance" and "negative/positive examples" → unhappy and happy film reviews
- structured-output: "catalogue", "extracted JSON" and "parses" → a price list and a filled form
- llm-hallucinations: "factual claim", "task" and "sampled replies" → states as fact; ask 6 times
- llm-calibration: "stated confidence", "ranking ability" and three meanings → how sure it says it is against how often it is right
- llm-distillation: digit pairs "00" and "11" and "scoring rule spreads it" → "left left" and "right right"
- model-merging: "position by position mixes unlike parts" → two numbers in swapped order averaging to 0
- reasoning-evaluation: "task family", "quantities" and "irrelevant shelf number" → a kind of problem, a shelf label that does not matter
- llm-limitations: the coin example did not say what "match" meant and used heavy meanings → tossed coins, same side up

Second read of 20 topics, changed 20. AI check, not a human review.

## Last pass


Read 20 topics, corrected 0. AI check, not a human review.

## By hand

- in-context-learning: example (and definition where it was abstract) rewritten as an everyday scene.

AI edit, not a human review.
