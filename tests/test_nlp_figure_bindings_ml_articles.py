"""Include the six NLP SVG/data checks in the existing article-math CI runner.

The figure suite executes frozen draft MDX; per-topic production suites separately
require its program and files to be identical to the published articles.
"""
from test_nlp_figures import NLPFigureChecks
