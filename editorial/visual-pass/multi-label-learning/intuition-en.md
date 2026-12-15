<h2 id="intuition">One photo can need several tags</h2>

One photo can contain both a bicycle and a person. Forcing it into a single category throws away part of the answer. Multi-label classification instead predicts every label that applies as a binary vector, unlike multi-class classification, which picks one choice from mutually exclusive options.

With L labels there are 2ᴸ possible subsets, including the empty set. A model does not have to list every subset: binary relevance simply trains one binary predictor per label. [Zhang and Zhou's review, SectionsII andIII-B.1](https://www.lamda.nju.edu.cn/publication/tkde13rev.pdf#page=3), defines the setting and this baseline. Here we use a small constant predictor so every fitted probability and score stays easy to check. Read [Bernoulli models](/en/wiki/bernoulli-binomial/) first.
