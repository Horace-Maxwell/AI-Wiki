"""Eight checks execute production NLP task MDX; no draft fallback."""
class ProductionNLPTaskFigureChecks(__import__('test_nlp_task_figures').NLPTaskFigureChecks):
    production=True
