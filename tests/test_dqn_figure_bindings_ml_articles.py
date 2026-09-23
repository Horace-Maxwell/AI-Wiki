"""Production DQN figures; never fall back to manuscripts."""
class ProductionDQNFigures(__import__('test_dqn_figures').DQNFigures):
    production=True
