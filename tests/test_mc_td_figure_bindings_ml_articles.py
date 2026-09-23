"""Production MC/TD figures; never use draft fallback."""
class ProductionMCTDFigures(__import__('test_mc_td_figures').MCTDFigures):
    production=True
