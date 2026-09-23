"""Production bandit figures; never fall back to manuscripts."""
class ProductionBanditFigures(__import__('test_bandit_figures').BanditFigures):
    production=True
