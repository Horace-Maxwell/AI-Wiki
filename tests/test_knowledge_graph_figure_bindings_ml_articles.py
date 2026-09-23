"""Production MDX knowledge-graph figures: no draft fallback."""
class ProductionKnowledgeGraphFigureChecks(__import__('test_knowledge_graph_figures').KnowledgeGraphFigureChecks):
    production=True
