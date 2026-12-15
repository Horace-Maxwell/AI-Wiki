<h2 id="intuition">固定这条样本，选择它的通道邻居</h2>

一张图可能有几百个特征通道，但一个训练批次里可能只有一张图。组归一化就在这张图里面算统计量：先把通道分成几组，每组汇总自己组内的通道和空间位置数值。同批里的另一张图不会影响这一组的均值。

[Wu与He的2018年论文第3节](https://www.ecva.net/papers/eccv_2018/papers_ECCV/papers/Yuxin_Wu_Group_Normalization_ECCV_2018_paper.pdf)用索引集合来定义分组。固定的[PyTorch 2.8 GroupNorm文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.GroupNorm.html)要求组数能整除通道数，使用有偏方差，并为每个通道各学一个尺度和平移。训练和评估都按当前输入计算统计量。

这里的分组是预先指定的划分，不是自动寻找相似通道的聚类算法，也不要求前一层用分组卷积。
