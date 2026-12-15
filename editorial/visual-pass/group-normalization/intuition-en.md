<h2 id="intuition">Keep the sample, choose its channel neighbors</h2>

An image can have hundreds of feature channels while a training batch may hold only that one image. Group normalization computes statistics inside that image: it splits the channels into groups, and each group pools its own channel and spatial values. Another image in the batch adds nothing to that group's mean.

[Wu and He's 2018 paper, Section 3](https://www.ecva.net/papers/eccv_2018/papers_ECCV/papers/Yuxin_Wu_Group_Normalization_ECCV_2018_paper.pdf) defines these groups using index sets. The fixed [PyTorch 2.8 GroupNorm documentation](https://docs.pytorch.org/docs/2.8/generated/torch.nn.GroupNorm.html) requires the group count to divide the channel count, uses biased variance, and learns one scale and shift per channel. Both training and evaluation compute statistics from the current input.

The groups are a fixed split you choose, not a clustering method that finds similar channels. They also do not require grouped convolutions in the layer before.
