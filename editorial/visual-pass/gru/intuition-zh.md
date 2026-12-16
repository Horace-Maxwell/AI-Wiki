<h2 id="intuition">只有两扇门，公式仍要看清</h2>

GRU 使用一个隐藏状态向量和两个 sigmoid 门：更新门把旧状态与候选混合起来，重置门改变旧信息进入候选的方式。它没有 LSTM 那种独立的单元状态向量，但更小的状态接口并不代表所有 GRU 实现都一样。

[Cho等人的2014年论文第2.3节、式5—8](https://arxiv.org/pdf/1406.1078v3)把重置放在循环矩阵乘法之前；固定的[PyTorch 2.8 GRU文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.GRU.html)明确采用另一种候选计算，并解释了其中的差别。本篇把两种约定都实现出来，让检查点复现能按方程核对，而不只看 GRU 这个名字。
