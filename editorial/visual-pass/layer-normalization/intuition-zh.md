<h2 id="intuition">归一化一个token，还是整段序列？</h2>

设想一个形状为(2, 2, 3)的张量：两条样本、两个时间步、三个特征。只说“做层归一化”还没定下具体怎么算。只归一化最后的特征轴，每个token各用自己的均值和波动；把最后两个轴一起归一化，两个时间步就共用一套均值和波动。两者都能写成LayerNorm调用，干的活却不一样。

[Ba、Kiros与Hinton的2016年论文第3节](https://arxiv.org/pdf/1607.06450v1)对单条训练样本的一层隐藏单元算统计量，循环形式则在每个时间步分别计算。固定的[PyTorch 2.8 LayerNorm文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.LayerNorm.html)用`normalized_shape`指定末尾维度，逐元素学习尺度和平移，且训练和评估都直接按当前输入算统计量。
