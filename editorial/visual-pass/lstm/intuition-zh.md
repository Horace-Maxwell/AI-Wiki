<h2 id="intuition">保存单元状态，再决定露出多少</h2>

LSTM 维护两个相关的状态：单元状态 c 和可见隐藏状态 h。门控决定旧单元内容留多少、新内容加多少，以及通过 h 露出多少。把 c 和压缩后的输出分开，为信息和导数提供了一条特定路线，但不保证无限长的有用记忆。

[Hochreiter与Schmidhuber的1997年论文第4节](https://www.bioinf.jku.at/publications/older/2604.pdf)描述了带输入/输出门及固定自连接的加法记忆单元。遗忘门属于后续发展，包括[Gers、Schmidhuber与Cummins于2000年接受发表的稿件](https://sferics.idsia.ch/pub/juergen/FgGates-NC.pdf)。本篇实现与固定[PyTorch 2.8 LSTM文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.LSTM.html)门方程一致的现代无窥孔、无投影形式，不重建1997架构的每个细节。
