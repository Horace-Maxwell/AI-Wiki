<h2 id="intuition">Summarize a neighborhood, lose some detail</h2>

A maximum tells you whether a window holds a large activation. An average tells you its overall level. Neither keeps the full pattern: (1, 3) and (3, 1) have the same maximum and the same average. Pooling trades spatial detail for a local summary, and a stride greater than one can also cut the number of output positions.

[Deep Learning, Section 9.3](https://www.deeplearningbook.org/contents/convnets.html) explains local pooling and why it is used. The fixed [PyTorch 2.8 AvgPool 2d](https://docs.pytorch.org/docs/2.8/generated/torch.nn.AvgPool2d.html) and [MaxPool 2d](https://docs.pytorch.org/docs/2.8/generated/torch.nn.MaxPool2d.html) documents lay out choices that change actual values: padding, stride, rounding and the average divisor. We use a complete one-dimensional example so you can check every forward value and backward contribution.
