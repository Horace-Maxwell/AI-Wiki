# Repairing paper guides

The guides in `editorial/papers/out/job-NN.json` are written, but a script found mistakes in them. Its list for each file stands in `editorial/papers/results/job-NN.txt`. A watcher writes that list again a few seconds after every save.

Read `editorial/papers/BRIEF.md` and `editorial/papers/out/example.json` first. Then take the job files you were given, one after the other:

1. Read the list for the file and repair every line in the job file itself. Keep the keys and their order.
2. `proof N needs page, where, find`: every entry in `proof` has three keys. `page` is the number in `=== page N ===` of `.paper-text/<id>.txt`. `where` is the place a reader looks for, such as "Table 2", "Figure 4" or "Section 4.1". `find` is 3 to 8 words copied exactly from that page.
3. `the paper has no Section 3.2`: open the text and name a section, table or figure that exists. The numbers must be the paper's own (some papers use I, II, III or have no numbers; then use the heading's words).
4. `uses unexplained names` or `hard words not explained`: the reader has never heard of MNIST, CIFAR-10, VGG or a "prior". Say what the thing is ("a set of 70,000 pictures of handwritten digits"), or explain the word in `words`. In `one` and `like` the word may not appear at all. Never just delete the word and leave a sentence that says nothing.
5. `more than 3 numbers`: keep the one or two that make the point.
6. `a sentence of N, limit M`: split it, or drop the detail that helps least.
7. When you change a result, open the page and read the table row or sentence again. Right column, right system, right data set, right unit.
8. Every change goes into English and Chinese alike: same facts, same numbers, same scene.

Then wait for the new list. Go on to the next file only when the list says `0 problems`. Change no other files, run no git command.
