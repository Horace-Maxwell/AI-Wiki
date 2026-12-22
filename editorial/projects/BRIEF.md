# Guided projects

A project page lets a beginner build one working AI program in small steps, inside the page. The reader has done the first lessons of this site: they know variables, lists, `if`, loops, functions and `print`, and little else. When they finish, they must be able to explain to a friend how the program works.

`src/data/projects/text-classification.json` is a finished project. Read it completely before you write. Copy its level of language and its rhythm, not its sentences.

## The file

One JSON file per project: `editorial/projects/out/<id>.json`, with the same keys in the same order as the example. Every text has `en` and `zh`. Code is a list of lines, in `en` and in `zh`. Do not write `out`: the checker runs the code and puts the real output into `editorial/projects/results/<id>.out.txt`; read it there.

- `level`: 1, 2 or 3, and `minutes`: an honest estimate for a beginner (15 to 45).
- `build`: one sentence, what the reader will have at the end.
- `scene`: an everyday situation, then the trick in plain words. No history, no "in this project you will".
- `steps`: 4 to 6. Each one adds one idea and prints something worth looking at.
  - `title`: what the reader does ("Count the words").
  - `text`: why this step is needed, and any new piece of Python in it. Explain every function or method the reader may not know (`split`, `append`, `random.Random`, `sorted` …) the first time it appears.
  - `code`: at most 30 lines. It can use everything from the steps before.
  - `seen`: what the output says, with its numbers. Look at the real output first, then write this. Work one number out so the reader can check it.
  - `try`: one small change with something to notice.
- `yours`: 2 or 3 tasks without steps. `ask`, `hint`, `answer` (code), `seen`. At least one shows a way the program fails.
- `limits`: what this small program cannot do, and what a real system does differently. Say only what you are sure of.

## The code

- Python's standard library only: `random`, `math`, `json`, `collections`, `string`, `statistics`. No files, no network, no `input`, no `eval`.
- Plain code: short names that say what they hold, simple loops, no lambda, no classes, no clever one-liners. In level 1 projects no comprehensions at all; later ones may use very short ones.
- Random numbers come from `rng = random.Random(1)`, so that everybody gets the same result. Create it again at the start of any step whose numbers `seen` talks about.
- Everything together runs in under 2 seconds.
- No line wider than 60 characters. Printed lines too (count a Chinese character as two).
- The two programs are the same program: only the words inside quotation marks and the comments differ. Chinese text that is cut into words has spaces between the words.
- Pictures in text use `#` and `.`.
- All data is made up for the project; say so once. No real people, brands or statistics.

## The language

Same rules as everywhere on this site: short sentences (at most 24 words, 46 characters in Chinese), everyday words, no jargon without saying what it does, no hype ("powerful", "magic", "simply"), no formula signs. Words such as model, training, parameter, vector, gradient, probability distribution need a plain explanation or a plainer word. The Chinese is written for Chinese readers, not translated word by word.

## The check

A watcher runs `scripts/check-projects.py` a few seconds after every save, writes what the code prints into `editorial/projects/results/<id>.out.txt`, and writes what is wrong into `editorial/projects/results/<id>.txt`. Work until it says `0 problems`. Then read your own page once more as a 14-year-old: does every step say why it is there? Does every number in `seen` stand in the output? Is the order of the steps the order in which a person would think of them?

Create only the JSON files you were given. Change nothing else, run no git command.
