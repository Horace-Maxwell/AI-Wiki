"""Eleven generative figure checks execute production MDX without fallback."""
class ProductionGenerativeFigureChecks(__import__('test_generative_figures').GenerativeFigureChecks):
    production=True
