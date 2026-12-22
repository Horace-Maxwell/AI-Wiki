# Timeline in plain words: brief

The timeline has 300 events. Their descriptions are careful but written for historians. Each event gets one plain text that a 14-year-old who knows nothing about AI follows on the first read. The careful description stays on the page under "Details".

## What to write, per event, in English and in Chinese

- `en`: 1 or 2 short sentences, at most 34 words together, at most 22 words each.
- `zh`: 1 or 2 short sentences, at most 62 characters together.

First say what happened, with the person, group or machine as the subject: "Alan Turing asked how we could tell whether a machine thinks." Then, if there is room, say what it changed or why people still talk about it.

## Rules

1. Use only facts in the event's own `title`, `description` and date, or in the site's article on its first topic (`src/content/articles/en/<topic>.mdx`). Nothing from memory. If the description says that something is uncertain or disputed, stay on the safe side of it: "may have", "is said to".
2. No "first", "invented", "proved" or "best" unless the description says exactly that.
3. No technical word without saying what it does: not "resolution theorem proving" but "a way for a program to prove statements step by step". A name of a method may follow its explanation.
4. Do not begin with the date (it stands next to the text) and do not only repeat the title.
5. Do not use: simply, just, obviously, basically, powerful, crucial, groundbreaking, revolutionary, landmark, milestone, pave the way; 显然, 其实, 至关重要, 开创性, 革命性, 里程碑, 奠定基础.
6. Chinese is written as Chinese, with the same facts as the English. Full-width punctuation. Keep Latin names of people as they are in the Chinese title.

## Output

One JSON file per job, at the path given in the job: `{ "<event id>": { "en": "…", "zh": "…" }, … }`, all events of the job, in order. Write the texts yourself; no scripts, no subagents, no terminal commands, no git, no changes to any other file. A watcher checks the file a few seconds after each save and writes what it finds to `editorial/timeline/results/job-NN.txt`. Save after every 10 events, read the result and fix what it reports. Then go to the next job.
