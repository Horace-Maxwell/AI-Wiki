<h2 id="intuition">Finding a pattern is not naming its cause</h2>

A workshop logs two binary indicator lights, A and B. Eight observations contain three `00` pairs, one `01`, one `10`, and three `11`. The lights agree more often than they disagree, and you can study that pattern without a column naming which machine mode produced each row.

That is the starting point of unsupervised learning: the fitting objective uses observations without supplied target labels. Even without labels, you still choose an objective, a model family, and what the output should preserve. "Let the data speak" specifies none of those choices.

Different questions call for different outputs:

| Question | Output | A useful check |
|---|---|---|
| Which records should be grouped together? | A partition, overlapping groups or a hierarchy | Stability and agreement with a justified similarity measure; external classes when available |
| Which information should a compact code retain? | A representation or embedding | Reconstruction under a stated distortion, retrieval or a separately evaluated downstream task |
| Which observations are probable? | A probability mass or density model | Predictive log likelihood on held-out observations |
| Which records deserve inspection? | An anomaly ranking or decision region | False alarms and missed events against the operational task |

No universal "unsupervised accuracy" exists. A code can reconstruct every pixel while preserving background rather than the object of interest, and a clean partition can separate recording devices rather than machine modes. The [clustering guide](https://scikit-learn.org/1.7/modules/clustering.html#clustering-performance-evaluation) separates external partition comparisons from internal geometric criteria; neither gives a cluster number a scientific meaning on its own.
