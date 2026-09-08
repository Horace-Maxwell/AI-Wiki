"""Seven figure checks must use production MDX, never a written-draft fallback."""
class ProductionTextFeatureFigureChecks(__import__('test_text_feature_figures').TextFeatureFigureChecks):
    production=True
