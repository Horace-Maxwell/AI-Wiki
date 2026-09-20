"""Ten independent alignment/geometry checks execute production MDX."""
class ProductionAlignmentFigureChecks(__import__('test_alignment_figures').AlignmentFigureChecks):
    production=True
