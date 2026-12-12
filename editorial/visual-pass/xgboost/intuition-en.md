<h2 id="intuition">Give the next tree a correction to make</h2>

Four samples have feature values 0, 1, 2, 3 and targets 0, 0, 4, 4. Suppose the current model predicts zero everywhere. The next tree should leave the first two samples alone and raise its prediction on the last two—yet how large should that correction be, and is the extra leaf worth its penalty?

XGBoost ties that question directly to a regularized objective. It uses derivatives of the current loss to score a candidate tree, solves for the best leaf corrections inside that fixed structure, and searches tree structures greedily. Chen and Guestrin's 2016 paper also addresses how those calculations scale to large, sparse datasets through split-search and memory-layout designs. [Original paper, sections 2–4](https://arxiv.org/pdf/1603.02754).

This chapter implements the objective calculation and several rounds of one-feature regression stumps, keeping every arithmetic result exact. It does not implement the XGBoost library, distributed training or its full set of objectives. The broader stagewise idea belongs to [gradient boosting](/en/wiki/gradient-boosting/); the distinct focus here is the second-order, regularized tree score.
