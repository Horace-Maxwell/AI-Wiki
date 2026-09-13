"""Fifteen figure checks execute actual production MDX with no fallback."""
class ProductionVariationalFigureChecks(__import__('test_variational_figures').VariationalFigureChecks):
    production=True
