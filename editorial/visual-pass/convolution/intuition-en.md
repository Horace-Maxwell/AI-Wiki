<h2 id="intuition">Intuition: local patterns can occur anywhere</h2>

An edge can show up in any part of an image. Learning a separate detector for every spot wastes parameters and ignores the structure of the image. A convolutional layer reuses one small kernel across positions: it multiplies matching entries of a local window and the kernel, then adds them up to get a response.

Machine-learning frameworks usually compute **cross-correlation**, without flipping the kernel as in the strict mathematical definition of convolution. A learned kernel can still represent the needed pattern, but hand checks and comparisons with signal-processing formulas must keep one convention. [D2L: convolutions for images](https://d2l.ai/chapter_convolutional-neural-networks/conv-layer.html)
