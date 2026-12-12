<h2 id="intuition">Group the connections before grouping the coordinates</h2>

Suppose a graph of shared visitor interest connects six museum exhibits: exhibits 0–2 are strongly linked to one another, exhibits 3–5 are strongly linked to one another, and a weaker edge joins 2 and 3. We want two groups that keep the strong links inside each group. No exhibit needs to sit near a Euclidean centroid.

Spectral clustering replaces the original coordinates with new ones built from a graph's eigenvectors. The graph defines what counts as similar, the eigenvectors find directions that vary slowly across strong links, and a final discrete step turns those real coordinates into groups. Those are three separate choices, and a good eigensolver cannot rescue a poorly chosen similarity graph. [Von Luxburg's tutorial](https://arxiv.org/abs/0711.0189) develops these connections and separates several spectral algorithms.

Here we implement one specific version: normalized spectral bisection, using the second eigenvector and a sweep over thresholds. It returns two nonempty groups. It is not the full family of multiway methods, nor an implementation of the scikit-learn class with its default settings.
