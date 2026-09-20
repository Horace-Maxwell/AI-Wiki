"""Fifteen figure checks execute production MDX, never preflight programs."""
class ProductionDiffusionFigureChecks(__import__('test_diffusion_figures').DiffusionFigureChecks):
    production=True
