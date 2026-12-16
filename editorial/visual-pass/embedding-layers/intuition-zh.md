<h2 id="intuition">整数选一行，不衡量含义</h2>

token编号12并不比编号6“有两倍含义”。编号只是从嵌入表里挑出一行的标签，挑出的实数向量交给后面的计算使用。同一个编号重复出现时，每次都会选到同一行参数，因此各次出现的梯度必须累加在一起。

[Bengio等人的2003年论文第2节](https://jmlr.org/papers/volume3/bengio03a/bengio03a.pdf)把词特征存成“词表大小×特征维度”的矩阵，并与语言模型一起训练；固定的[PyTorch 2.8 Embedding文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.Embedding.html)将其描述为按输入索引取出对应向量的查找表。查表本身只是这一层的操作，有用的表示来自训练任务、数据与周围模型。
