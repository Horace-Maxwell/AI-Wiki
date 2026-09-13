"""Ten figure checks execute production codec/metrics MDX without fallback."""
class ProductionCodecsMetricsFigureChecks(__import__('test_codecs_metrics_figures').CodecsMetricsFigureChecks):
    production=True
