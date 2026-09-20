"""Fifteen independent figure checks execute published MDX."""
class ProductionPretrainingFigureChecks(__import__('test_pretraining_figures').PretrainingFigureChecks):
    production=True
