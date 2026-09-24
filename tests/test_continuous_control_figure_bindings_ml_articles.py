"""Production continuous-control SVG checks, with no draft fallback."""
class ProductionContinuousControlFigures(__import__('test_continuous_control_figures').ContinuousControlFigures):
 production=True
