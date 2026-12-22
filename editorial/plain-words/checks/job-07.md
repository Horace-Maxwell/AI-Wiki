- dependency-parsing: "rooted", "node", "root 0" unexplained in English → made-up starting point, numbered 0
- semantic-role-labeling: "spans" unexplained → pieces of the sentence
- coreference: why was hard to parse ("best link chain", "cluster") → picking each best match need not give the most likely grouping
- relation-extraction: last example sentence was muddled, "entity pair" unexplained, lesson yes-or-no though there are five labels → 1 in 4 to 21 in 24, pair of names, lesson softmax
- topic-models: Chinese used 词分布 unexplained → 常见词按比例混合、用词规律
- latent-dirichlet-allocation: "smoothing belief" and sampling steps too hard → mild starting assumption; topic numbers may swap
- machine-translation: said 8 other words remain; there are 7 → 7
- seq2seq: did not say the task is reversing → "Reversing"
- teacher-forcing: why too technical; 前缀 unexplained → correct earlier symbols, 正确的前文
- exposure-bias: "prefix" unexplained, why hard to read → correct earlier symbols; own mistakes with old answers
- text-summarization: "dropping one no" had no sentence to drop it from → the article's sentence quoted
- reading-comprehension: "legal span", "normalizing" → unbroken piece, pieces that run forwards
- dialogue-systems: gave costs without the +1 for a right answer, so the sum could not work → all three values
- semantic-parsing: why unreadable ("typed outputs", "worlds that split rules") → test on tables where the programs disagree
Checked 20 topics, changed 14. AI check, not a human review.

## Second read
- dependency-parsing: "Constrained search compares whole legal trees" and "loop, not a tree" → arrows going in a circle
- constituency-parsing: "flat word tags" and "probabilistic grammar" → labelling words one by one
- semantic-role-labeling: "grammatical subject flips" and "passive" → the order of the words changes, who did what stays
- coreference: "mentions", "entity" and "joining each mention to its best match" → names and words for the same person or thing
- information-extraction: "qualifiers", "core items" and "provenance" → notes such as "not", "maybe" and who said it
- relation-extraction: "entities" and two stories in one example → one score that rises for the wrong reason
- sentiment-analysis: "+2 and -2", "conflict" and "word-flip rules" → plus 2 and minus 2 cancelling two strong opinions
- text-classification: "predefined categories", "abstains", "coverage" and "majority baseline" → groups, passing items on, commonest group
- topic-models: "statistical word pattern" and the meaning of "fold-in" → words that appear together
- latent-dirichlet-allocation: "starting preference over topic mixtures" and three meanings → a starting guess that leaves room for other topics
- machine-translation: "source language", "length" not in the article, and two ideas in the example → one dropped "not"
- seq2seq: "error signals flow back to how the input is summarized" → a writing mistake also teaches the reader
- teacher-forcing: "BOS 0 1 0" and "0 1 0 EOS" written as code → learning to say "cat sat"
- exposure-bias: "prefix shift" meaning full of jargon → true text in training against its own text in use
- text-summarization: "word budget", a 12/13 overlap score → one lost "No" that sends visitors to a shut door
- question-answering: "knowledge boundary", "grounded reader" and "retrieval hit rate" → search misses, wrong answers, "I don't know"
- reading-comprehension: "0 supported dates", "abstain" and "output distribution" → the right reply is "no answer"
- natural-language-inference: "premise", "hypothesis", "entailment" and "shortcuts" in the example → it may or may not be true
- dialogue-systems: scores of +1, -3 and 0.1 that did not show why asking pays → a second answer that disagrees sends you to a person
- semantic-parsing: "executable program", "lightweight" and "outputs 2" → instructions a computer can run; a program that always says 2

Second read of 20 topics, changed 20. AI check, not a human review.

## Last pass


Read 20 topics, corrected 0. AI check, not a human review.
