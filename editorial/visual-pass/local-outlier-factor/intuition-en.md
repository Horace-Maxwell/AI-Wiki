<h2 id="intuition">Intuition: unusual compared with whom?</h2>

Suppose an archive receives requests from two workstations: one sends timestamps close together, while the other works at twice that spacing. A rule that flags every large neighbor distance can treat the second workstation's ordinary rhythm as suspicious. Local outlier factor (LOF) instead asks whether a record sits in a much sparser neighborhood than its own neighbors do.

Take seven invented coordinates on a line: `0, 1, 2, 20, 22, 24, 60`, with no assigned anomaly labels. At two-neighbor scale, the first three and the next three form two separated groups with different spacing, yet LOF gives both triplets the same pattern: `7/8, 4/3, 7/8`. The last record scores `259/24`, about `10.79`, because its neighbors are relatively close to each other while far from it. Neither `4/3` nor `10.79` is a probability that a request is harmful.

LOF uses nearest-neighbor geometry and then compares local scales without needing cluster assignments. Breunig, Kriegel, Ng and Sander introduced LOF at SIGMOD 2000 to express local isolation as a degree rather than only a binary label. [Original paper](https://cse.hkust.edu.hk/~raywong/comp5331/References/LOFIdentifyingDensityBasedLocalOutliers.pdf)
