"""Ten checks execute production speaker/VAD MDX without draft fallback."""
class ProductionSpeakerVADFigureChecks(__import__('test_speaker_vad_figures').SpeakerVADFigureChecks):
    production=True
