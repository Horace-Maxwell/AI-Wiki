<h2 id="intuition">Spend the next label where it can resolve a question</h2>

A model faces seven unlabeled items when you can only afford three labels. Active learning uses the answers already collected to decide which item to label next. The aim is useful prediction at lower labeling cost, not simply making the model ask questions.

Pool-based methods pick from an existing set of inputs, stream-based methods decide whether to label each arriving input, and query synthesis requests a newly constructed input. [Settles's survey, Sections 2–3](https://burrsettles.com/pub/settles.activelearning.pdf#page=10), describes these settings and query strategies. Our example uses a fixed pool and a deterministic labeling oracle. No network or human service is called by the program.
