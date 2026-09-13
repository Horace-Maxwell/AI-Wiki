"""Eight checks execute published topic-model MDX, never draft fallbacks."""
class ProductionTopicModelFigureChecks(__import__('test_topic_model_figures').TopicModelFigureChecks):
    production=True
