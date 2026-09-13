"""Sixteen figure checks execute actual production MDX without fallback."""
class ProductionVQGANFigureChecks(__import__('test_vqgan_figures').VQGANFigureChecks):
    production=True
