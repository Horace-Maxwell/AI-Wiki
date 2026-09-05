"""Run independent learning-theory and neural-foundation checks."""
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parents[1]
loader = unittest.TestLoader()
suite = unittest.TestSuite()
for pattern in ['test_bias_regularization_articles.py','test_neural_basics_articles.py']:
    suite.addTests(loader.discover(str(root/'tests'),pattern=pattern))
result = unittest.TextTestRunner(verbosity=1).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
