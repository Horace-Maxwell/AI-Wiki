"""Eleven checks execute production speech MDX without a draft fallback."""
class ProductionSpeechRecognitionFigureChecks(__import__('test_speech_recognition_figures').SpeechRecognitionFigureChecks):
    production=True
