"""Nine checks execute production speech SSL MDX without draft fallback."""
class ProductionSpeechSSLFigureChecks(__import__('test_speech_ssl_figures').SpeechSSLFigureChecks):
    production=True
