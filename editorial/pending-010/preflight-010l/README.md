# SAM提示编码与掩码解码准备

此目录未计入正式文章。原创NumPy程序使用给定图像嵌入和随机参数，完整计算首版SAM风格的提示编码与掩码解码前向；没有图像骨干、训练、预训练权重、视频追踪或文本接口。后续SAM2/3只作版本比较，不能将本程序当成它们的实现。

```sh
.venv/bin/python editorial/pending-010/preflight-010l/sam_decoder.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010l -p 'test_sam_decoder.py'
```

实际环境Python3.12.4、NumPy1.26.4。`output.json`为真实执行输出，`test-output.txt`记录21项检查通过。没有下载权重或运行上游程序。固定源文件指纹和实际范围见 [证据](../source-evidence-010l.json)，细节见 [研究记录](../../../docs/research/010-sam-preparation.md)。

本地契约：单张HWC图像嵌入、一个提示集合、有限XY点/XYXY正尺寸框、点标签-1/0/1；dense mask输入为图像嵌入空间尺寸的四倍，保留实数logit。默认32维4头两层；Fourier频率是固定随机缓冲，MLP/注意力参数随机初始化。支持小型矩形特征作为计算教学扩展，不声称复制原始1024方形图像预处理。

多掩码选择内部索引1–3，单掩码索引0；它们不是argmax与候选列表的两种写法。质量回归输出没有sigmoid，可超出[0,1]。`resize_logits`只用于无抗锯齿的logit双线性插值，不替代PIL图像变换。稳定性空并集返回NaN。程序仅做前向，测试不是有限差分训练验收。

文件尚未冻结，可以继续改善；以后改动须更新实际输出并重跑受影响检查。准备中的事实或算例不能直接增加出版数量。
