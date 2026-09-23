"""Production RL figures; never use draft fallback."""
class ProductionRLFoundationFigures(__import__('test_rl_foundations_figures').RLFoundationFigures):
    production=True
