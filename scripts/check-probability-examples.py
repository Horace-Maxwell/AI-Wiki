"""Run independent probability and statistical-inference article checks."""
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
loader = unittest.TestLoader()
suite = unittest.TestSuite()
for pattern in [
    'test_covariance_binomial_articles.py',
    'test_count_process_articles.py',
    'test_probability_inference_articles.py',
    'test_limit_theorem_articles.py',
    'test_estimation_articles.py',
    'test_bayesian_prediction_articles.py',
    'test_interval_bootstrap_articles.py',
    'test_information_objectives_articles.py',
]:
    suite.addTests(loader.discover(str(root / 'tests'), pattern=pattern))
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
