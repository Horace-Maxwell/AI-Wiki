<h2 id="intuition">两条平滑曲线，两个不同中心</h2>

分数可以是任意实数。sigmoid 把它压进 (0, 1)，tanh 把它压进 (−1, 1)。靠近零时，两者都会对小变化作出明显反应；远离零时，两条曲线都会变平。这种变平叫饱和，会影响网络中传递的导数。

logistic sigmoid 适合参数化伯努利输出，或控制零到一之间的门；tanh 允许带符号的响应，并且关于原点对称。单凭值域，不能证明输出校准良好或网络容易训练。[D2L第5.1.2.2—5.1.2.3节](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html)给出定义与导数形状。[《深度学习》第6.2.2.2节](https://www.deeplearningbook.org/contents/mlp.html)解释为什么与sigmoid搭配的损失会改变饱和的后果。

先读[人工神经元](/zh/wiki/artificial-neuron/)和[链式法则](/zh/wiki/chain-rule/)。本篇分别比较数学值、浮点值与损失导数，不从一张曲线图推断全部结论。
