"""Nine checks execute production dialogue/transfer MDX, without fallback."""
class ProductionDialogueTransferFigureChecks(__import__('test_dialogue_transfer_figures').DialogueTransferFigureChecks):
    production=True
