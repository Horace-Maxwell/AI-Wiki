<h2 id="intuition">汇总邻域，也丢掉一些细节</h2>

最大值看窗口里有没有较大的激活，平均值看整体水平。两者都不会留下完整模式：(1, 3) 和 (3, 1) 的最大值和平均值都一样。池化拿掉一些空间细节，换来局部摘要；步幅大于 1 时，还能减少输出位置。

[《深度学习》第9.3节](https://www.deeplearningbook.org/contents/convnets.html)说明局部池化以及这样做的动机。固定的[PyTorch 2.8 AvgPool2d](https://docs.pytorch.org/docs/2.8/generated/torch.nn.AvgPool2d.html)和[MaxPool2d](https://docs.pytorch.org/docs/2.8/generated/torch.nn.MaxPool2d.html)文档写明了会影响实际数值的选项：填充、步幅、取整和平均分母。下面用一个完整的一维例子，把每个前向值和反向贡献都算出来核对。
