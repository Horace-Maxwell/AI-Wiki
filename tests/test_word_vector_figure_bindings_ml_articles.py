"""Eight word-vector figure checks execute production MDX without fallback."""
class ProductionWordVectorFigureChecks(__import__('test_word_vector_figures').WordVectorFigureChecks):
    production=True
