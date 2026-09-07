# 分割组算术准备

`segmentation_fixtures.py` 是准备阶段的原创算术检查：混淆矩阵指标、逐图/数据集IoU聚合反例、缺失类别约定、原始U-Net尺寸链与交叉熵符号。它不是完整分割模型，不计入正式正文或项目数量。

```sh
python3 editorial/pending-010/preflight-010i/segmentation_fixtures.py
```

程序已实际执行，确定性结果在 `output.json`。输入是程序中列明的合法矩阵与固定572尺寸；辅助函数尚不是面向任意不可信输入的生产API。完整网络、梯度/边界测试和双语章仍待完成。原论文读取范围与符号差异见 `docs/research/010-segmentation-foundations-preparation.md`，不能把下载成功或算术断言通过写成方法完整复现。
