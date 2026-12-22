# Outlines for the eleven other projects

Follow the outline; improve the example if you find a clearer one. Lesson and topic ids must be taken from these lines.

## time-series · level 1 · "Guess tomorrow's ice cream sales" / “猜猜明天卖多少冰淇淋”
Lessons: lists, loops, functions, loss. Topics: time-series-forecasting.
1. Four weeks of daily sales in one list (28 numbers you make up: weekends high, a slow rise from week to week, small bumps). Print them as text bars, one line per week or per day of two weeks. 2. First guess: tomorrow is like today. Write a function that measures how far off a way of guessing is on average, over the last two weeks. 3. Better guess: like the same day last week. Compare the two errors. 4. Add the rise: same day last week plus the average change between weeks. 5. Guess all of week 5, then compare with the real week 5 that was kept hidden until now.
Tasks: a heat wave day that no past day can tell you about; how the error grows when you guess three weeks ahead; which day of the week is hardest.

## recommendation · level 1 · "Which film will Mia like?" / “米娅会喜欢哪部电影？”
Lessons: lists, loops, functions, probability. Topics: collaborative-filtering, cold-start, recommendation-systems.
1. Stars from 1 to 5 that six made-up people gave to six made-up films, in dictionaries, with gaps. 2. How alike are two people? The average difference on films both have seen. 3. Find the person most like Mia. 4. Guess Mia's stars for a film she has not seen: the average of the two most similar people who saw it. 5. Test: hide stars we do know, guess them, measure the average miss, and compare with always guessing 3.
Tasks: somebody new who has rated nothing (what happens, what could you show them?); a film nobody has rated; two people who like the same films but one always gives one star less.

## image-classification · level 1 · "Read a number drawn in squares" / “认出方格里的数字”
Lessons: images, lists, loops, functions. Topics: image-classification, nearest-centroid, convolution.
1. A picture is a grid: digits 0, 1, 2, 3 (or more) as rows of 5 by 7 squares with `#` and `.`. Print two next to each other. 2. How different are two pictures? Count the squares that differ. 3. Guess: the digit with the fewest differing squares. 4. Smudge: turn a few random squares over, then guess again; print one smudged picture. 5. Test with 50 smudged pictures each for 2, 6, 10 and 14 changed squares: how many are right?
Tasks: move a digit one square to the right and watch the guess fail although a person sees the same digit; which two digits get mixed up most; add a digit of your own.

## small-language-model · level 2 · "A machine that invents names" / “会起名字的机器”
Lessons: next-word, probability, sampling, counting-words. Topics: ngram-models, smoothing-language-models, sampling-temperature.
1. About 30 made-up names for villages in a story (English: Oakford, Milbrook …; Chinese: 桃花村、清溪镇 …; the two lists have the same length). A name is a row of letters with a start and an end mark. 2. Count which letter follows which. 3. Pick the next letter at random, letters seen more often more often; explain `rng.choices`. 4. Write ten names. 5. Look at two letters back instead of one: compare the names. 6. Count how many invented names are copies from the list.
Tasks: let names start with a letter you choose; three letters back (almost everything becomes a copy: why?); how long are the names compared with the real ones?

## retrieval · level 2 · "Build a small search engine" / “做一个小搜索引擎”
Lessons: counting-words, vectors, exp-log. Topics: information-retrieval, tf-idf, inverted-index.
1. Eight short notes with a title and one or two sentences about everyday things (made up: opening hours of a library, how to water a cactus …). 2. Score a note: how many words of the question are in it? 3. Trouble: words such as "the" and "is" count as much as "cactus". Give rare words more weight: number of notes divided by the number of notes with this word, then the logarithm; say in plain words what it does. 4. Rank the notes and print the best with its title, so the reader sees where the answer comes from. 5. Say "I do not know" when nothing fits. Test six questions with known answers.
Tasks: a question with another word for the same thing (bike, bicycle) fails; repair it with a small list of same-meaning words; a very long note wins too often.

## reinforcement-learning · level 2 · "Teach a robot to find the way out" / “教机器人找到出口”
Lessons: decisions, loops, functions, probability. Topics: q-learning, exploration-exploitation, markov-decision-processes.
1. A small floor plan of squares (4 by 5) with a start, a wall or two, a hole and an exit. Print it. 2. A robot that walks at random: how many steps does it need on average? 3. A table with one number for every square and direction: how good was it to go there? All zero at first. Explain the rule for changing a number: a little towards the prize now plus most of the best number in the next square. 4. Let it walk 300 times, mostly taking the best-looking direction, sometimes a random one. Print the steps needed at walk 1, 10, 50, 300. 5. Print the plan with an arrow in every square.
Tasks: never try anything new (chance 0): what happens; move the exit after training: the old table misleads the robot; make the hole cost less.

## tabular · level 2 · "Ripe or not? Let the computer draw the line" / “熟了没有？让电脑来画线”
Lessons: neuron, yes-or-no, training-loop. Topics: logistic-regression, perceptron, gradient-descent.
1. Twenty made-up mangoes: how soft (0 to 10), how much they smell (0 to 10), ripe or not. A few do not fit the pattern. 2. Give each of the two numbers a weight, add them and a starting value, squeeze the sum into 0 to 1. Try weights by hand and count the right answers. 3. Let the program change the weights a little after each mango, in the direction that makes the miss smaller. 4. Repeat 200 rounds and print the misses going down. 5. Test on eight mangoes it has not seen; compare with always saying "ripe".
Tasks: a mango that is soft but does not smell; what happens when one label is wrong; add a third number that has nothing to do with ripeness and see its weight stay small.

## causal · level 2 · "Does the vitamin work? Find the hidden cause" / “维生素真的有用吗？找出藏起来的原因”
Lessons: probability, loops, functions. Topics: confounding, causal-inference, randomized-experiments.
1. A made-up school of 2,000 pupils made by a small program: some do sport; those who do sport take vitamins more often and also run faster; the vitamin itself does nothing. 2. Compare pupils with and without the vitamin: a big difference! 3. Split by sport and compare again: the difference nearly disappears. Explain why. 4. Hand out the vitamin by a coin toss: the simple comparison is now right. 5. Give the vitamin a true effect of 2 seconds: do both ways find it?
Tasks: a hidden cause you did not write down; fewer pupils (40): how much do the results jump; ice cream and drowning, another pair with a hidden cause (summer), as a small simulation.

## generative · level 3 · "Draw new faces" / “画出新的笑脸”
Lessons: images, probability, sampling, overfitting. Topics: generative-models, autoregressive-models, generative-memorization.
1. Eight small faces, 7 by 7 squares, drawn with `#` and `.`: happy and sad ones, with small differences. Print two side by side. 2. For every square: in how many faces is it black? Print that as digits. 3. Draw a new face: every square decides for itself with that chance. Messy: the squares do not know about each other. 4. Draw row by row: the next row is picked from rows that followed this row in some face. Now the parts fit together. 5. Draw 200 faces: how many are new, how many are copies?
Tasks: only happy faces; count faces with one happy and one sad half; two rows back instead of one gives more copies.

## reproduction · level 3 · "Was it luck? Check a claim fairly" / “是运气吗？公平地检查一个说法”
Lessons: probability, loops, functions. Topics: hypothesis-testing, permutation-tests, reproducibility.
1. Two ways to do the same small task with random numbers (for example two robots throwing balls into a bucket with chances 0.60 and 0.65); one single run with 20 throws says the worse one wins. 2. Repeat that run 10 times: the winner changes. 3. Many more throws: the result settles. Print the gap for 20, 200, 2,000 and 20,000 throws. 4. How big a gap does luck alone make? Put all throws in one bag, deal them out again at random 1,000 times and count how often the gap is as big as ours. 5. Write an honest sentence of the result with the numbers.
Tasks: try 20 useless changes and keep the best: it looks good although nothing works; how many throws are needed to see the difference in most runs; two robots that are equally good.

## model-service · level 3 · "Let other programs ask your model" / “让别的程序来问你的模型”
Lessons: functions, errors, decisions, using-llms. Topics: model-serving, data-drift.
1. A small finished model as a function: soft and smell of a mango in, chance of ripe out (weights given). 2. Programs talk in text: turn a question in JSON into numbers and the answer back into JSON; explain JSON. 3. Bad questions: missing number, text instead of a number, a number out of range, broken JSON. Answer each with a clear message instead of crashing. 4. Tests: a list of questions with the answer you expect, run by a function. 5. A diary: keep every question; compare the average softness of today's questions with the mangoes the model learned from, and warn when they differ a lot.
Tasks: `true` counts as the number 1 in Python: find and close that hole; answer 100 questions and measure how many fail; write down when you would go back to the old model.
