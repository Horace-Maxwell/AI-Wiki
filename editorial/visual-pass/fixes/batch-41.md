# Batches 33 and 38, round 2 (numbers only)

Claude has already changed the kmeans-initialization zh card r2 to 最佳对; keep it.

Change no wording. Build only these hand-typed numbers from the code:
1. kmeans-initialization:
   - the step 1 caption's "0, 2, 4, 100, 122": format it from d2_0;
   - the step 4 caption's "prob 1 on record 4": derive the record from the argmax of d2_0.
2. catboost:
   - prefix step 1, "round 1 residuals (1, 0, 1, 0)": build it from r1_res;
   - ordered-vs-full step 2, "(sum 2)": compute it as the sum of the red labels.
