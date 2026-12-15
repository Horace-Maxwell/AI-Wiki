<h2 id="intuition">平滑的门，也会向零以下凹下去</h2>

ReLU 保留正输入、丢弃负输入；GELU 与 SiLU 则把输入乘以零到一之间的平滑权重，部分保留负输入，而给很负的输入很小的权重。因此曲线会在零以下先下降、再上升：它们平滑，但不单调。

这会影响局部导数的解释。负导数不一定是代码错误，它可能正是所选激活的性质。反过来，“平滑”也不表示“处处导数非零”，两种函数在负侧都有驻点。

[Hendrycks与Gimpel的GELU论文固定v5第2节](https://arxiv.org/pdf/1606.08415v5#page=2)定义高斯加权与近似。[Elfwing、Uchibe与Doya固定v3第2.2节](https://arxiv.org/pdf/1702.03118v3#page=3)定义SiLU和以其导数为基础的dSiLU。先读[sigmoid与tanh](/zh/wiki/sigmoid-tanh/)以及[高斯分布](/zh/wiki/gaussian/)。
