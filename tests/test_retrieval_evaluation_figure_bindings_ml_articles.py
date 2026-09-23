"""Production retrieval figures with no draft fallback."""
class ProductionRetrievalEvaluationFigures(__import__('test_retrieval_evaluation_figures').RetrievalEvaluationFigures):
    production=True
