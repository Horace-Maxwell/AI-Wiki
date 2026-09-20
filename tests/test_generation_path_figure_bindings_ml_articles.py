"""Eleven figure checks execute production MDX without preflight fallback."""
class ProductionGenerationPathFigureChecks(__import__('test_generation_path_figures').GenerationPathFigureChecks):
    production=True
