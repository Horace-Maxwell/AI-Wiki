"""Nine figure checks execute production MDX without fallback."""
class ProductionStructuredNlpFigureChecks(__import__('test_structured_nlp_figures').StructuredNlpFigureChecks):
    production=True
