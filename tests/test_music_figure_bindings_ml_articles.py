"""Eleven music figure checks execute actual production MDX without fallback."""
class ProductionMusicFigureChecks(__import__('test_music_figures').MusicFigureChecks):
    production=True
