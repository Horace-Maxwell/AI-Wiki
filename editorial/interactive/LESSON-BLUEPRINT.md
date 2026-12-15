# Lesson blueprint, 4–45

Read LESSON-STANDARD.md first. Lessons 1–3 in `src/content/lessons/` are the model for tone, length and structure.

**The story.** The cold drinks stand runs through code, math and learning: five days, `temps = [10, 15, 20, 25, 30]`, `sold = [32, 43, 62, 74, 91]`, knob 3, average miss 1.6. From lesson 34 the story is guessing the next word, and it ends at the Transformer explainer, where the reader can read every number.

**Format.** One MDX file per language with the frontmatter `description` and `remember` (3 lines). Components: `PythonCell`, `Quiz`, and the widget named below, always `client:load` (the PythonCell prop is `code`; add `breaks` when the cell is meant to fail). The same code, numbers, questions and order in both languages; only words a reader sees differ. Python names stay English; in Chinese, explain each new name once. No LaTeX before lesson 19; after that only after the numbers. Headings: the worked example, the idea, an easy mistake (容易出错的地方), your turn (试一试) with a hidden answer, check yourself (检查一下) with two questions.

**New** lists the only words and Python features a lesson may introduce. Anything not listed there or earlier must not appear.

## Code

| # | id | Idea and worked example | New | Easy mistake |
| --- | --- | --- | --- | --- |
| 4 | lists | Keep five days in one box: `sold = [32, 43, 62, 74, 91]`; `sold[0]` is 32; `len(sold)` 5; `sum(sold)` 302; average 60.4; `sold.append(84)` | list, position (starts at 0), len, sum, append | `sold[5]` fails with five items: last position is 4; `sold[-1]` gives the last |
| 5 | decisions | Over 25 °C, put out extra ice. `if temperature > 25:` … `else:`. Run with 28, 25, 12. Then the miss: if guess is bigger than sold, subtract the other way round; `abs(30 - 32)` is 2 | comparison, True/False, if, else, indent, abs | `if temperature = 25` fails: `==` asks, `=` puts |
| 6 | loops | Average miss by machine. `for t in temps: print(3 * t)`; then `for i in range(5)` pairing temps[i] with sold[i], adding to `total`; result 8, then 1.6 as in lesson 1 | for, range, running total | Setting `total = 0` inside the loop: result 1 |
| 7 | functions | Put the calculation in a box: `def guess(knob, temperature): return knob * temperature`; then `average_miss(knob)` calls it; average_miss(2) is 20.4, (3) is 1.6, (4) is 19.6. Finish with a loop over knobs 1–4 that finds the best: the training idea from lesson 1, now written by the reader | def, input, return, calling | print instead of return: the answer is shown but `None` comes back |
| 8 | counting-words | Which word follows "the"? Text "the cat sat on the mat the cat ran". `text.split()`; a dict counts words: the 3, cat 2; then count only words after "the": cat 2, mat 1. This is the smallest language model, used again in lesson 34 | string split, dictionary, key, `in` | Reading a missing key fails; check with `in` first |
| 9 | errors | Three errors, one habit: read the last line, then the line number. NameError (`tempreture`), TypeError (`"3" + 4`), IndexError (`sold[5]`). Fix each. Then a wrong answer with no error: `302 / 4` as the average of five days | error name, line number, print to look inside | No error message does not mean the answer is right |
| 10 | numpy | `import numpy as np`; `temps * 3` multiplies all five at once; `np.abs(temps * 3 - sold).mean()` is 1.6 in one line, replacing the loop of lesson 6; shape `(5,)`; a 2-row table has shape `(2, 5)` | library, import, array, shape, mean | A list times 3 repeats the list; an array times 3 multiplies |

## Math

| # | id | Idea and worked example | Widget | New | Easy mistake |
| --- | --- | --- | --- | --- | --- |
| 11 | functions-graphs | Function = machine: same input, same output. f(x) = 3x from the stand; then f(x) = 2x + 1 as a table 0→1, 1→3, 2→5, 3→7, then dots, then a line. Last, x² : 0, 1, 4, 9 is not a line | FunctionPlot | function, x, f(x), axis, square | f(x) is not f times x |
| 12 | slope | How fast does it change? From 10° to 20°, sales on the line 3x go 30→60: up 30 over 10 is 3. Slope = up ÷ across. Positive, zero, negative | SlopePlot (line) | slope, rise, run | A higher line is not a steeper line |
| 13 | derivatives | x² has a different slope everywhere. Near x = 3, take a step 1: (16 − 9)/1 = 7; step 0.1: (9.61 − 9)/0.1 = 6.1; step 0.01: 6.01; it closes in on 6. Pattern 2x: at 1 it is 2, at 2 it is 4. Reader slides the step towards 0 | SlopePlot (curve) | derivative, step | Derivative is the slope there, not the height there |
| 14 | chain-rule | Heat up 1° → 3 more cups → 6 dollars each → 18 dollars. Rates multiply: 3 × 6. Then one squared example: y = (3x)², x = 2: inner 6, outer slope 12, total 36; check with step 0.001: about 36.009 | ChainMachine | chain rule, link | Multiply the links, do not add them |
| 15 | many-knobs | Guess = a × temperature + b. Two knobs; hold one still and nudge the other: the change in the average miss tells which way to turn. The list of slopes, one per knob, is the gradient. Example: height = a² + b² at a = 2, b = 1: height 5, slopes 4 and 2, gradient (4, 2). One small step (0.1) against it: a 1.6, b 0.8, height 3.2 | TwoKnobMap | gradient, hold still | The gradient points uphill; to get lower, go the other way |
| 16 | vectors | A drink as numbers: [sweet, sour]: lemonade [2, 3], cola [4, 1]. Draw as arrows; add them: [6, 4]; twice: [4, 6]. Length of [3, 4] is 5 | VectorPlane | vector, dimension, length | Order matters: [2, 3] is not [3, 2] |
| 17 | dot-product | A customer likes [5, 1] (sweet, sour). Score: lemonade 2×5 + 3×1 = 13; cola 4×5 + 1×1 = 21: cola suits better. Same direction large, right angle 0, opposite negative. This is the score attention uses later | VectorPlane (dot) | dot product, score | Big numbers also make a big score, not only a similar direction |
| 18 | matrices | Two customers × two drinks in one go. Customers [[5, 1], [1, 4]], drinks as columns [[2, 4], [3, 1]]: scores [[13, 21], [14, 8]]. Every cell is one dot product, clickable | MatrixGrid | matrix, row, column, shape rule (inner sizes match), `@` | Rows times columns; shapes (2, 3) @ (2, 2) fail |
| 19 | exp-log | Doubling: 1, 2, 4, 8, 16. Exponential with base e ≈ 2.718: always positive, grows fast: exp(0) = 1, exp(1) ≈ 2.718, exp(2) ≈ 7.389. Logarithm goes back: log(7.389) ≈ 2. Why we want it: 0.1 × 0.1 × 0.1 becomes adding three times −2.303 | FunctionPlot (exp, log) | exponent, e, exp, log | log(0) does not exist; log of a number below 1 is negative |
| 20 | probability | A bag: 5 red, 3 blue, 2 green. 0.5, 0.3, 0.2, adding to 1. Draw 10, then 1,000 times on the page and watch the shares settle. Given "not red": blue is 3/5. Average of a payout as a weighted sum | DrawBag | probability, distribution, given (conditional) | After five reds in a row (putting each back), red is still 0.5 |

## How machines learn

| # | id | Idea and worked example | Widget | New | Easy mistake |
| --- | --- | --- | --- | --- | --- |
| 21 | fit-a-line | One knob is stuck at 0 cups for 0°. Add a second: cups = w × temperature + b. Reader drags w and b. Best straight line for the five days by squares: w = 2.98, b = 0.8 | LineFit | weight w, bias b, prediction | A line close to the dots is not proof it works at 60° |
| 22 | loss | One number for "how wrong". Square each miss, then average: knob 3: (4+4+4+1+1)/5 = 2.8. Why square: no minus signs, and one big miss counts more: misses 1,1,1,9 against 3,3,3,3: same average 3, squares 21 against 9 | LineFit (squares drawn) | loss, mean squared error | Loss 0 on known days is not the aim by itself |
| 23 | gradient-descent | Turn the knob by slope, not by trial. For cups = w × t: slope = average of 2 × (w t − sold) × t. At w = 2 the slope is −914. Step: w ← w − 0.001 × slope: 2, 2.914, 3.0054, 3.0145. Learning rate too big: 0.003 jumps away | DescentPlot | learning rate, step, converge | Forgetting the minus sign climbs |
| 24 | yes-or-no | Will a customer come back? Score from −6 to 6 becomes a chance with the S-curve: sigmoid(0) = 0.5, (2) ≈ 0.881, (−2) ≈ 0.119. Loss = −log(chance given to what happened): 0.9 → 0.105, 0.1 → 2.303 | SigmoidPlot | classification, sigmoid, cross-entropy | 0.5 is "no idea", not "half true" |
| 25 | softmax | Three drinks with scores 2, 1, 0. exp: 7.389, 2.718, 1; sum 11.107; shares 0.665, 0.245, 0.090. Reader drags scores. Adding 10 to all changes nothing. Loss for the right drink | SoftmaxBars | softmax, logit | Scores are not chances until softmax |
| 26 | overfitting | Memorising five days with a bendy curve against a line. New days decide. Split: learn from some days, test on others. Reader raises the bend and sees training miss fall while test miss rises | BendyFit | training set, test set, overfitting | Choosing the model by looking at the test set |

## Networks

| # | id | Idea and worked example | Widget | New | Easy mistake |
| --- | --- | --- | --- | --- | --- |
| 27 | neuron | Several inputs, one answer: weather 28°, weekend 1: 3 × 28 + 10 × 1 + 1 = 95. Dot product plus bias | NeuronPlay | neuron, input, weights | A neuron here is arithmetic, not a brain cell |
| 28 | activation | Two straight machines in a row are one straight machine: 3 × (2x + 1) + 4 = 6x + 7. ReLU: keep positives, else 0. Sum of two ReLUs makes a bend; reader builds a tent | BendBuilder | activation, ReLU | Without a bend, more layers add nothing |
| 29 | layers | XOR: "exactly one of two" cannot be split by one line. Two hidden ReLU neurons solve it: h1 = ReLU(a + b), h2 = ReLU(a + b − 1), out = h1 − 2 h2; all four cases by hand | XorNet | layer, hidden layer, forward pass | Deeper is not always better |
| 30 | backprop | Who caused the miss? x = 2, w1 = 3, w2 = 4, target 20: h = 6, out 24, loss 16; slopes: out 8, w2 48, h 32, w1 64. Same chain rule as lesson 14, from the end backwards. Check each by a small nudge | BackpropGraph | backpropagation, backward pass | The slope uses the values of the forward pass |
| 31 | training-loop | Put it together in NumPy: the XOR network learns by itself. Four lines: predict, loss, slopes, step. Epoch, batch. Loss printed as it falls. Fixed random seed | NetTrainer (2-D dots) | epoch, batch, seed | Loss falling on training data only |
| 32 | images | A picture is a grid of numbers. A 3 × 3 window slides over a 6 × 6 picture; the vertical-edge window lights up at edges. Reader paints the picture and the window. Then pooling | ConvPaint | pixel, kernel, convolution, pooling | One shared window, not a new one per position |
| 33 | sequences | "Dog bites man" and "man bites dog" have the same words. Keep a memory: new = 0.5 × old + input. Inputs 1, 0, 0 fade: 1, 0.5, 0.25. Why long sentences are hard, and why attention came next | MemoryFade | sequence, hidden state, RNN | Memory is a fixed-size list of numbers |

## LLMs

Use the site's own small model in `public/models/mini` wherever a real model is shown; say it is small.

| # | id | Idea and worked example | Widget | New | Easy mistake |
| --- | --- | --- | --- | --- | --- |
| 34 | next-word | Lesson 8 with shares: after "the": cat 2/3, mat 1/3. Write sentences by drawing. Then the real small model on the same task | NextWordCount | language model, next-word distribution | Writing one word at a time is still all it does |
| 35 | tokens | Why not words, why not letters. Merge the most common pair, step by step, on "low lower lowest". Then cut the reader's own text with the small model's tokenizer | TokenCutter | token, vocabulary, byte-pair merging | Tokens are not always words; counting letters is hard for a model |
| 36 | embeddings | Each token gets a row of numbers from a table. Toy 2-D map: cat [4, 1], dog [4, 2], car [1, 5]; dot products compare them. Then nearest neighbours in the small model | EmbeddingMap | embedding, lookup | Nobody writes these numbers; training finds them |
| 37 | attention | In "the cat sat because it was tired", "it" must look back. Scores → softmax → weighted average. Scores 2, 1, 0 (lesson 25) on values [1, 0], [0, 1], [1, 1]: [0.755, 0.335] | AttentionMix | attention, weight, weighted average | Weights say where it looks, not why |
| 38 | qkv | Query: what am I looking for. Key: what do I offer. Value: what I pass on. Three matrices make three lists from one token. A full 2-token example by hand with ÷ √2 | QkvSteps | query, key, value, scaling, head | Q, K and V are learned, not typed |
| 39 | no-peeking | Training asks every position for its next word, so later words must be hidden: score −∞ gives weight 0. Order: add a position list to each token | MaskGrid | mask, position | The mask hides later tokens, not earlier ones |
| 40 | transformer-block | Attention (talk) → add → small network (think) → add, with normalisation first; repeat. Follow the sizes: 3 tokens × 4 numbers all the way | BlockTour | block, residual connection, layer normalisation | Each token keeps its own row all the way through |
| 41 | sampling | Same scores 2, 1, 0 at temperature 0.5, 1, 2. Top-k. Same prompt on the small model | SoftmaxBars (temperature) | temperature, top-k, sampling | Low temperature is steadier, not truer |
| 42 | train-tiny-gpt | What `scripts/interactive/train_mini.py` did: 537 thousand knobs, only this site's articles, guess, loss, backprop, step. Loss from 7.6 to 3.8; what that means: e^−3.84 ≈ 0.021 (read the loss from model.json), against 1/2048 at random | LossCurve | parameters, training steps, held-out loss | It learned wording habits, not facts |
| 43 | chat-assistant | Base model continues text; instruction examples teach answering; people's choices teach preference. The conversation is one long text with roles | RoleTranscript | pretraining, fine-tuning, preference training, prompt | The chat format is text too |
| 44 | using-llms | It knows only its training text and what is in front of it. Retrieval: find the page by dot product, paste it in. Tools: it writes a request, a program runs it. Agent: repeat until done | RagSteps | context window, retrieval, tool, agent | The model asks for the tool; it does not run it |
| 45 | limits | It picks likely words, and likely is not the same as true. Four habits: ask for sources and open them, check numbers by running code, keep private data out, keep a person in charge of decisions. Then where to go next: explainer, courses, encyclopedia | TruthGame | hallucination, verification | A confident tone is not evidence |

## Links for lesson 45

Use exactly these: `/zh/explainers/transformer/`, `/en/explainers/transformer/`; `/zh/courses/`, `/en/courses/`; `/zh/catalogue/`, `/en/catalogue/`. Any other address in a request is out of date.
