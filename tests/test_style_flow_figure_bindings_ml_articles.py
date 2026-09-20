"""Fourteen figure checks execute actual production MDX without fallback."""
class ProductionStyleFlowFigureChecks(__import__('test_style_flow_figures').StyleFlowFigureChecks):
    production=True
