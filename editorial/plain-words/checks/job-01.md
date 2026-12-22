- transformer: "weighted mixing at every position", "projection" hard → plain
- self-attention: "label vector", "permutation equivariance" meaning dense → plain
- multihead-attention: "query, key, and value projections" in meaning → what a head does
- causal-masking: Chinese said "guessing position 2 you see words 1 and 2" → position 2 sees 1 and 2 and predicts word 3; word meanings leaned on other hard words → plainer
- positional-encoding: word meanings leaned on other hard words → plainer
- rotary-embeddings: word meanings leaned on other hard words → plainer
- encoder-decoder-llm: "decoder queries read keys and values" meaning unreadable → writing half looks up the reading half
- bert: "final vector", "a vector added" in meanings → list of numbers
- pretraining-objectives: word meanings leaned on other hard words → plainer
- masked-language-modeling: word meanings leaned on other hard words → plainer
- sentencepiece: "encoding, decoding", "fullwidth", 正规化 unexplained → plain
- tokenizer-unigram: "best-path decoding", "total string weight" jargon → two ways to cut ab
Checked 20 topics, changed 12. AI check, not a human review.

## Second read
- transformer: "neural network", "attention", "Transformer blocks" were not explained → said in everyday words; meanings reworded
- self-attention: "blend", "order cues or masks" and the query and key meanings needed rereading → plain wording
- multihead-attention: "attention tracks" and "lookup view" meant nothing to a beginner → several ways of deciding which words matter, side by side
- causal-masking: "positions in attention", "shifted training targets" and "target shifting" → hiding later words and asking for the next one
- positional-encoding: "plain self-attention" and "extrapolation" wording was hard → a model that only sees which words are there; waves and longer texts in plain words
- rotary-embeddings: the clock example did not say what the hands stood for, and "relative spacing" was hard → one turn of 10 degrees per place, sums kept
- relative-position: "relative offsets", "clipped" and "scalar bias" → counting the distance between words
- encoder-only-models: "reading stack", "task head" and "tagging" → the reading half of a Transformer
- decoder-only-models: "left-to-right Transformer stack", "reading stack", "chain rule" → the writing half only, one piece at a time
- encoder-decoder-llm: "causal decoder" was not explained → the two halves named in plain words
- bert: "two-way reading Transformer", "text spans" and four percentages → plain jobs and 10 words split 8, 1, 1
- gpt: "fine-tuned its weights", "prompting" and "stored weights" → trained further versus examples in your message
- t5: "framing every task", "spans", "architecture" → text in, text out, in plain words
- pretraining-objectives: "objective", "baselines", "raw loss" were inside words → the first practice task and what it can see
- next-token-prediction: "assign probabilities", "boundary events" and "boundary rules" → a chance for every next piece, including the end
- masked-language-modeling: the example said "hiding both 2 parts" and could not be followed → "foot" and "ball"; last sentence made plain
- tokenizer-bpe: "subword vocabulary" and "adjacent pair of symbols" → gluing the two symbols that most often sit together
- sentencepiece: "normalization" and "training and serving" → clean-up, and cutting the same way in training and in use
- tokenizer-unigram: "assigns a probability", "decoding", "sample splits" and three word meanings → scores, best cut, all cuts
- scaling-laws: the example was a formula with a square root → a score with a lowest possible value, falling from 4.2 to 2.7

Second read of 20 topics, changed 20. AI check, not a human review.

## Last pass


Read 20 topics, corrected 0. AI check, not a human review.
