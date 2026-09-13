# 下一组语音自监督：发现线索，尚未核读全文

2026-09-13。在011h最终构建等待期间检索下一组wav2vec（目录明确Wav2vec 2.0）与hubert。这里只读了搜索返回的题名、摘要片段和项目入口；未下载/阅读全文、未固定GitHub提交、未检查许可或运行代码，因此不构成逐篇来源审校或新增正文。

- wav2vec 2.0原论文：[NeurIPS2020记录](https://papers.nips.cc/paper_files/paper/2020/hash/92d1e1eb1cd6f9fba3227870bb6d7f07-Abstract.html)、[论文PDF](https://papers.nips.cc/paper_files/paper/2020/file/92d1e1eb1cd6f9fba3227870bb6d7f07-Paper.pdf)、[arXiv2006.11477](https://arxiv.org/abs/2006.11477)。待核遮盖位置、量化目标、对比损失/负样本、多样性项和监督微调；不能把原始wav2vec、2.0或wav2vec-U混为同一训练方法。
- HuBERT：[arXiv2106.07447](https://arxiv.org/abs/2106.07447)。摘要片段提及离线聚类生成目标及遮盖预测；待核迭代目标更新、特征层/聚类选择、遮盖与未遮盖损失、后续CTC微调，区分作者实验与独立结论。
- 官方参考实现入口：[fairseq wav2vec](https://github.com/facebookresearch/fairseq/blob/main/examples/wav2vec/README.md)、[fairseq HuBERT](https://github.com/facebookresearch/fairseq/blob/main/examples/hubert/README.md)。当前main链接只作定位；后续先解析2026-09-04截点前的固定提交及许可，再缓存明确的README/源码片段。无上游执行或模型下载。
- 泛化问题的候选补充：[Robust wav2vec 2.0](https://arxiv.org/abs/2104.01027)，仅搜索标题/摘要片段，不据此写具体成绩。

下一步按两题共享数学与原始资料组织研究。原型应分别体现学习量化/对比目标与离线聚类伪标签的差异，而非同一遮盖分类例子改名。真实声学前端、预训练、数据集性能若未复现要明示。此前MFCC、CTC和Whisper可作已出版先修；其来源核读不能自动覆盖这两篇新论文。
