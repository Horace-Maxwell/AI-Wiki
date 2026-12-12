<h2 id="intuition">Count the cuts needed to separate a record</h2>

A workshop logs two sensor readings. Most pairs sit between zero and two, while one pair is (9,9). A random horizontal or vertical cut often separates that distant pair right away, whereas telling two nearby readings apart usually takes more cuts.

Isolation Forest turns that observation into a ranking: it grows randomly partitioned trees, routes each record through them, and gives shorter average paths a higher anomaly score. There are no class labels and no fitted leaf means. The method introduced by Liu, Ting and Zhou at ICDM 2008 relies on isolation itself rather than an explicit distance or density estimate. [Original paper](https://cs.nju.edu.cn/zhouzh/zhouzh.files/publication/icdm08b.pdf)

An anomaly is still defined by the task. A rare sensor reading could be a fault, a new operating mode or a transcription error. The algorithm cannot distinguish those explanations from geometry alone. In our example, (9,9) and (90,90) get the exact same score because both take the same branches in every fitted tree. That is a useful first clue about what the score actually measures.

The [decision-tree chapter](/en/wiki/decision-trees/) explains space partitions. Here the split is sampled, not chosen to improve a supervised loss. [Extra Trees](/en/wiki/extra-trees/) also samples thresholds, but then compares candidate splits against targets; this detector does neither that comparison nor leaf regression.
