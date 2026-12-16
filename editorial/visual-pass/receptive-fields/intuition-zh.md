<h2 id="intuition">窗口很宽，中间仍可能有空洞</h2>

一个输出的感受野可以跨过五个输入位置，却只用到位置 0、2、4。另一个输出连着七个可能的输入位置，对中心的敏感度却是端点的二十倍。跨度、连上的输入和实际影响，回答的是三个不同的问题。

[《深度学习》第9.2节](https://www.deeplearningbook.org/contents/convnets.html)说明局部操作层层叠加如何让感受野变大。[Araujo、Norris与Sim的2019年Distill文章](https://distill.pub/2019/computing-receptive-fields/)推导出它们的大小和位置，并明确指出空洞与边界效应。下面在小型线性网络里同时算出几何范围和实际导数，不把理论跨度当作测得的影响图。
