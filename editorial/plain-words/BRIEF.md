# "In plain words": brief

Every encyclopedia article gets a short box above its text for someone who knows nothing about AI. A 14-year-old who can do primary-school arithmetic must understand it on the first read. The article below it stays as it is.

## What to write, per topic, in English and in Chinese

| Key | What | English | Chinese |
| --- | --- | --- | --- |
| `what` | What it is and what it is for | at most 45 words | at most 80 characters |
| `like` | One concrete everyday example with real things and, when it helps, small numbers | at most 55 words | at most 100 characters |
| `why` | Where the reader meets it, or what goes wrong without it | at most 35 words | at most 60 characters |
| `words` | 2 to 4 hard words or symbols the article uses near its start, each with a plain meaning | at most 18 words each | at most 32 characters each |

Also `lesson`: the id of the one lesson that prepares the reader best (list below), or `null` if the topic needs no lesson (most history, people and society topics).

## Rules

1. Read the article first (`src/content/articles/en/<topic>.mdx` and `zh/<topic>.mdx`). Everything you write must agree with it. If the article limits a claim, do not remove the limit.
2. No formulas, no Greek letters, no code in `what`, `like` and `why`. No technical word unless you explain it in the same sentence.
3. `like` is an example, not a slogan. Bad: "like a brain". Good: "You have 3 red and 7 blue socks in a drawer. Guess before you look: blue is right 7 times out of 10." Say "Suppose" or "Imagine" (设想、假设) for made-up examples. Never invent a study, a person, a quote or a statistic.
4. A comparison must match how the thing really works. If the comparison breaks at an important point, choose another one.
5. History topics: `what` says what happened and when, `like` says what it was like at the time or gives one concrete thing people did (from the article), `why` says what it changed.
6. Short sentences. Start with the thing, not with "In the field of AI". Do not repeat the article's own first sentence. Do not use: simply, just, obviously, basically, powerful, crucial, delve; 显然, 其实, 简单来说, 至关重要, 赋能, 深入.
7. Chinese is written as Chinese, with the same example and the same numbers as the English. Chinese uses full-width punctuation. Keep a term's English name in brackets only if Chinese readers really use it.
8. `words`: choose the words that would stop a beginner in the article's first section (for example "logit", "log", "softmax", "i.i.d."). `term` is written the way the article writes it. Do not explain the topic's own name there.

9. **Test every sentence of `what`, `like` and `why`:** would a 14-year-old who has never read about AI stop at a word? Then replace the word. Not allowed there without an explanation in the same sentence: encoder, decoder, query, key, value, projection, vector, matrix, linear system, feedback, gradient, distribution, parameter, layer, attention (outside attention topics), token, embedding, latent, objective, loss, optimise. Say what the thing does instead: "a list of numbers", "a score for how wrong it is", "how it changes when you turn one knob". Those terms belong in `words`.
   - Too hard: "Self-attention lets every position score and blend information. 'Self' means queries, keys and values all come from one input."
   - Right: "Self-attention lets each word in a sentence look at every other word and decide which ones matter for its own meaning. The word 'it' can find out what 'it' stands for."

## Output

One JSON file per job, exactly the path given in the job, UTF-8, valid JSON:

{
  "topic-id": {
    "lesson": "softmax",
    "en": { "what": "…", "like": "…", "why": "…", "words": [{ "term": "logit", "means": "…" }] },
    "zh": { "what": "…", "like": "…", "why": "…", "words": [{ "term": "logit", "means": "…" }] }
  }
}

Write the files yourself; no scripts that generate the text, no subagents, no changes to any other file. When a job's file is written, run `python3 scripts/check-plain-words.py <the file>` and fix what it reports, then go to the next job. Do not stop to ask.

## Example

"softmax": {
  "lesson": "softmax",
  "en": {
    "what": "Softmax turns a list of scores into shares that add up to 1. The highest score gets the biggest share, but the others keep some.",
    "like": "Suppose three films get scores 2, 1 and 0 from you. Softmax turns them into about 67%, 24% and 9%: how strongly you lean towards each, not only which one wins.",
    "why": "A chatbot does this for every possible next word, then picks one according to the shares.",
    "words": [
      { "term": "logit", "means": "a raw score before it becomes a share; it can be any number" },
      { "term": "distribution", "means": "all the possible results, each with its share, adding up to 1" }
    ]
  },
  "zh": {
    "what": "Softmax 把一串分数变成加起来等于 1 的份额。分数最高的占得最多，其他的也留有一点。",
    "like": "假设你给三部电影打了 2、1、0 分。Softmax 把它们变成大约 67%、24%、9%：不只看谁赢，还看你偏向每一部的程度。",
    "why": "聊天机器人每写一个词，都这样给所有候选词算份额，再按份额挑一个。",
    "words": [
      { "term": "logit", "means": "变成份额之前的原始分数，可以是任何数" },
      { "term": "分布", "means": "所有可能的结果和各自的份额，加起来是 1" }
    ]
  }
}

## Lessons

- **Start here**: `what-ai-does` (What AI actually does)
- **Code**: `first-code` (Your first line of code), `variables` (Variables: giving values a name), `lists` (Lists: many values at once), `decisions` (If this, then that), `loops` (Loops: let the computer repeat), `functions` (Functions: steps in a box), `counting-words` (Dictionaries: counting words), `errors` (Reading error messages), `numpy` (NumPy: whole rows at once)
- **Math**: `functions-graphs` (A function is a machine), `slope` (Slope: how fast things change), `derivatives` (Derivatives: slope at one point), `chain-rule` (The chain rule: one change causes the next), `many-knobs` (Gradients: many knobs at once), `vectors` (Vectors: numbers in order), `dot-product` (Dot product: how alike are two lists), `matrices` (Matrices: many dot products at once), `exp-log` (Exponentials and logarithms), `probability` (Probability: putting a number on chance)
- **How machines learn**: `fit-a-line` (Finding a line in data), `loss` (Loss: how wrong are we), `gradient-descent` (Gradient descent: walking downhill), `yes-or-no` (Answering yes or no), `softmax` (Softmax: choosing among many), `overfitting` (Memorising is not learning)
- **Neural network architecture**: `neuron` (One neuron), `activation` (Why a network needs a bend), `layers` (Stacking neurons into layers), `backprop` (Backpropagation: who is responsible), `training-loop` (The full training loop), `images` (Convolution: how to look at a picture), `sequences` (Recurrent networks: how to read in order)
- **Large language models**: `next-word` (Language models: guess the next word), `tokens` (Tokens: cutting up text), `embeddings` (Embeddings: turning words into numbers), `attention` (Attention: which words to look at), `qkv` (What Q, K and V are), `no-peeking` (No looking ahead), `transformer-block` (Assembling a Transformer), `sampling` (Temperature: safe or bold), `train-tiny-gpt` (Training a tiny GPT), `chat-assistant` (From autocomplete to assistant), `using-llms` (Retrieval, tools and agents), `limits` (Why it makes things up)
