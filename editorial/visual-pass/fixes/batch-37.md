# Batch 33 round 1

Claude already fixed these; keep the edits exactly:
- kmeans: figcaption "Both runs' SSE never increases before stabilizing"; alt no longer mentions the seven partition costs.
- kmeans-initialization: figcaption (en and zh) states the D² expected cost against a uniform pair and the optimum separately; bar "Best pair".
- dbscan step 1: "each have at least 4 …" / 各有至少 4 个邻居 (records 0 and 4 also reach record 8).

## kmeans
1. two-local step 4 talks about the SSE = 16 grouping, but its horizontal lines and r2 are dimmed red. Make them yellow in that step.
2. r5 ("7 partitions: min 4") appears in step 3, but only step 4 mentions it. Move it to step 4.
3. Hand-typed: "7 partitions: min 4", "(d = 2)", "(d = 1)", and the centers in the captions. Compute them.

## kmeans-initialization
1. `opt_2means = F(11, 3)` is hand-typed. Compute it from the 15 bipartitions.

## hierarchical-clustering
1. In the linkage scene card, "(0,1,2,3) | (4)" is row indices while A, B and C are coordinates. Label the card "row indices" / 行号.
2. The labels "A–B: 3, 4" and "B–C: 5, √27" need their linkage names: "single 3 / avg 4" and "complete 5 / Ward √27".
3. Hand-typed: "vs 4", "vs 9/2", "Δ = 27/2 vs 16", every cut tuple, "h=4: 3 groups" and "k=2: (0,1) | (2)". Format them from fit, cut_k and cut_height.

## dbscan
1. parameter-flip step 3 makes two changes at once (the +row run and the ε=0 duplicates), and the r5 line "Counts include self" appears unexplained. Split it into separate steps and mention r5 where it appears.
2. Hand-typed card strings: "0–3 | 4–7", "(0–8)" and "(0–8,10)". Compute them.
