<h2 id="intuition">Fewer bits per number</h2>

Quantization stores a neural network's numbers with fewer bits. Instead of a 32-bit or 16-bit floating-point number, each weight (learned parameter) becomes a small integer, often 8 bits. A shared scale factor sets how big one integer step is. Moving from 32 to 8 bits cuts memory to a quarter and lets chips use cheaper integer math. [§1][nagel]

Think of a ruler. A fine ruler has many marks; a coarse ruler has few. Quantization swaps the fine ruler for a coarse one and reads each number off the nearest mark. Every reading is slightly off, but it takes far less space to store.

This pays off because neural networks tolerate small, spread-out error well. Most trained networks lose little accuracy at 8 bits. Pushing lower, to 4 or 3 bits, takes more care. [Abstract][nagel]

Here is the scale of the saving. A 7-billion-parameter model takes 28 GB in 32-bit floats, 14 GB in 16-bit floats, 7 GB in 8-bit integers, and 3.5 GB in 4-bit integers.

This article shows how a number maps to an integer and back, which choices set the error, and how a full matrix multiplication runs on integers alone. Quantizing an already-trained model, plus the special trouble with large language models, is covered in the sibling article [post-training quantization](/en/wiki/post-training-quantization/).
