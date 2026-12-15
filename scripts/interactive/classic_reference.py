"""Reference answers from scikit-learn, used to check src/lib/classic-ml.ts.

Run: python3 scripts/interactive/classic_reference.py
"""

import json
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

rng = np.random.default_rng(4)
grid = [[a, b] for a in np.linspace(-0.93, 0.91, 9) for b in np.linspace(-0.92, 0.94, 9)]
cases = []
for kind in ("mixed", "corners"):
    x = rng.uniform(-1, 1, (60, 2))
    if kind == "mixed":
        y = (x @ [1, 0.7] + rng.normal(0, 0.35, 60) > 0).astype(int)
    else:
        y = (x[:, 0] * x[:, 1] < 0).astype(int)
    line = LogisticRegression(C=1.0, tol=1e-12, max_iter=10000).fit(x, y)
    start = x[:3]
    groups = KMeans(3, init=start, n_init=1, tol=0, max_iter=100).fit(x)
    pca = PCA().fit(x)
    cases.append({
        "points": x.tolist(), "sides": y.tolist(),
        "line": [*line.coef_[0].tolist(), line.intercept_[0]],
        "nearest": KNeighborsClassifier(5).fit(x, y).predict_proba(grid)[:, 1].tolist(),
        "tree": DecisionTreeClassifier(max_depth=3, random_state=0).fit(x, y).predict_proba(grid)[:, 1].tolist(),
        "margin": {f"{name}-{c}": SVC(C=c, kernel=k, gamma=4, tol=1e-8).fit(x, y).decision_function(grid).tolist()
                   for name, k in (("line", "linear"), ("curve", "rbf")) for c in (0.1, 1, 100)},
        "centres": groups.cluster_centers_.tolist(), "spread": groups.inertia_,
        "way": pca.components_[0].tolist(), "sizes": pca.explained_variance_.tolist(),
    })
out = Path(__file__).resolve().parents[2] / "tests/fixtures/classic-ml.json"
out.write_text(json.dumps({"grid": np.array(grid).tolist(), "cases": cases}) + "\n")
