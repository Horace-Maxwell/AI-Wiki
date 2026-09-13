"""Eight checks execute published sequence MDX; no draft fallbacks."""
class ProductionSequenceFigureChecks(__import__('test_sequence_figures').SequenceFigureChecks):
    production=True
