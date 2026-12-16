<h2 id="intuition">Two gates, but the formula still matters</h2>

A GRU uses one hidden-state vector and two sigmoid gates. The update gate blends an old state with a candidate; the reset gate changes how old information enters that candidate. There is no separate LSTM-style cell-state vector, but this smaller state interface does not make every GRU implementation the same.

[Cho and colleagues' 2014 paper, Section 2.3, equations 5–8](https://arxiv.org/pdf/1406.1078v3) defines the reset operation before a recurrent matrix multiplication. The fixed [PyTorch 2.8 GRU documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.GRU.html) explicitly uses a different candidate calculation and explains the difference. We implement both conventions so that a checkpoint reproduction can be checked against equations, not just the name GRU.
