"""Thirteen geometry/numeric checks execute production MDX without fallback."""
class ProductionMultimodalFigureChecks(__import__('test_multimodal_figures').MultimodalFigureChecks):
    production=True
