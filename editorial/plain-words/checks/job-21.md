- multimodal-fusion: "correlated sensor errors" hard → two sensors make the same mistakes
- vision-language-models: "bridge module", "frozen", "masked positions" → trained connector, plain words
- image-editing-models: "denoising", "condition on" → random speckle and redraw
- controlnet: "zero-initialized connections", "backbone" → locked original, added copy that starts at zero
- video-generation: "temporal layers" → frames share information
- multimodal-alignment: wrong, 8 points on a circle cannot lie on one line (the article uses two on the horizontal axis) → 2 pairs, left and right
- generative-evaluation: "moment distance 0", "0 overlap" → same average and spread, no generated number is real
- synthetic-data-generation: "matches every single column" overstated for samples; "downstream" → about right shares
- generative-memorization: "rank climbs fast" vague → 64 extra copies, rank 1st, about 3% per pick
- information-retrieval: "reranker", "candidate pool" → quick first pass, second pass
- boolean-retrieval: Chinese did not say bicycle-paint → 自行车喷漆笔记
- bm25: "k1", "b" unexplained; "factor 2.2" of what unclear → a word's score stays under 2.2 times
- vector-space-retrieval: "vector", "dot product" unexplained → list of weights, multiply and add
- dense-retrieval: "representation errors", "cached lists" → quick lookup skipped it or the numbers are poor
- sparse-neural-retrieval: example unreadable → weights and their penalties spelled out
- hybrid-search: "gets 2 votes" did not show the problem → it can beat a good item ranked 1st by one system
- cross-encoder-reranking: "exact 1st match" unclear → the search and the right sentence
- bi-encoders: "encoding paths", "dot product" → lists of numbers, multiply and add
Checked 20 topics, changed 18. AI check, not a human review.

## Second read

- multimodal-fusion: "streams", "product", "correlated errors", "shared prediction" → plain words
- vision-language-models: "connector", "trained further", "scored in training" → plain words
- text-to-image: "conditioned on", "independently", 1/4 per pixel unreadable → a grid and a lit row
- image-editing-models: "generative", "faithfulness", "tradeoff" → plain words
- controlnet: "spatial condition", "branch", "layout control" → plain words
- video-generation: "independently", "temporal" → plain words; example states the two methods clearly
- multimodal-alignment: "maps" left vague; terms in meanings ("modality", "Procrustes rotation or reflection", "point clouds") → plain words
- generative-evaluation: shares 1/8, 3/4, 1/8 too much to hold; "moments", "modes", "coverage" → plain words
- synthetic-data-generation: "downstream", "distribution", 4096 rows → plain words
- generative-memorization: "canaries", "audits", "average loss" → planted secret codes
- information-retrieval: example mixed Chinese and English and "撞中"; meanings say what k is
- inverted-index: "gaps (0, 3, 2, 2) instead of full IDs" unreadable → a book index
- boolean-retrieval: "operator precedence" and symbols hard → which part is read first
- bm25: "term saturation", "IDF", "length adjustment" meanings used hard words
- vector-space-retrieval: "(1, 1) and (4, 4)", "0.707", "direction", "geometry" → two notes of different length
- dense-retrieval: "compact learned lists", "dot product or cosine", "ANN recall" → plain words
- sparse-neural-retrieval: "vocabulary", "nonnegative weights", "inverted index", penalty sum → plain words
- hybrid-search: "ranker", "candidates", "scales", "min-max" → two search tools
- cross-encoder-reranking: "inside the same network", "shortlist from a first stage", "candidate ceiling" → plain words
- bi-encoders: "positive", "negatives", "representations", "cached" → right and wrong documents

Checked 20 topics, changed 20. AI check, not a human review.

## Last pass


Read 20 topics, corrected 0. AI check, not a human review.
