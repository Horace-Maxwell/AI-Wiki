"""Fifteen geometry/numeric checks execute production MDX without fallback."""
class ProductionGenerationEvaluationFigureChecks(__import__('test_generation_evaluation_figures').GenerationEvaluationFigureChecks):
    production=True
