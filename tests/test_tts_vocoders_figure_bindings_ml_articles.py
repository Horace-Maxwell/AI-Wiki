"""Fourteen checks execute production synthesis MDX without draft fallback."""
class ProductionTTSVocoderFigureChecks(__import__("test_tts_vocoder_figures").TTSVocoderFigureChecks):
    production=True
