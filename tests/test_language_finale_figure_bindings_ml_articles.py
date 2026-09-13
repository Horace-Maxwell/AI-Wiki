"""Eight checks execute production language-finale MDX without draft fallback."""
class ProductionLanguageFinaleFigureChecks(__import__('test_language_finale_figures').LanguageFinaleFigureChecks):
    production=True
