"""Run independent checks for classical supervised and unsupervised methods."""
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
loader = unittest.TestLoader()
suite = unittest.TestSuite()
for pattern in [
    'test_linear_ridge_articles.py',
    'test_lasso_logistic_articles.py',
    'test_naive_knn_articles.py',
    'test_kmeans_pca_articles.py',
    'test_*ml_articles.py',
]:
    suite.addTests(loader.discover(str(root / 'tests'), pattern=pattern))
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
