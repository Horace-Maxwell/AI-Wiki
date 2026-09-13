"""Eleven checks execute production MDX with no draft fallback."""
class ProductionLanguageTaskFigureChecks(__import__('test_language_task_figures').LanguageTaskFigureChecks):
    production=True
