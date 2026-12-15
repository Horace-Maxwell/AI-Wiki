<h2 id="intuition">带着状态继续，而不是每次重来</h2>

序列模型每次读进一个新值，同时留着前面传下来的状态。如果每个元素前都把状态重置，这个小网络可能照样能跑、形状也不报错，但循环上下文已经没了。如果把状态带进另一条无关序列，又可能把本该分开的信息混在一起。

[《深度学习》第10.1—10.2节](https://www.deeplearningbook.org/contents/rnn.html)用按时间展开的方式说明共享转移。固定的[PyTorch 2.8 RNN文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.RNN.html)给出带 tanh 或 ReLU 的 Elman 式递推。本篇写一层 tanh 网络，把状态数值、可训练参数和可选输出读出分开看清。
