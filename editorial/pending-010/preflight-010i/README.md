# 分割组算术准备

`segmentation_fixtures.py` 是准备阶段的原创算术检查：混淆矩阵指标、逐图/数据集IoU聚合反例、缺失类别约定、原始U-Net尺寸链与交叉熵符号。它不是完整分割模型，不计入正式正文或项目数量。

```sh
python3 editorial/pending-010/preflight-010i/segmentation_fixtures.py
```

程序已实际执行，确定性结果在 `output.json`。输入是程序中列明的合法矩阵与固定572尺寸；辅助函数尚不是面向任意不可信输入的生产API。完整网络、梯度/边界测试和双语章仍待完成。原论文读取范围与符号差异见 `docs/research/010-segmentation-foundations-preparation.md`，不能把下载成功或算术断言通过写成方法完整复现。

## 后续语义分割完整小网络

`semantic_segmentation.py`现已完成50参数的3×3/ReLU/1×1稠密像素分类器、全部参数/输入梯度、有效像素CE、混淆指标与两张合成图。`test_semantic_segmentation.py`的14项数值检查通过，输出在`semantic-output.txt`。正式版本在语义分割双语正文，15项正式检查含上述数值检查与1项双语结构检查，另核实际预测与图示data.json一致；不重复累计。

```sh
.venv/bin/python editorial/pending-010/preflight-010i/semantic_segmentation.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010i -p 'test_semantic_segmentation.py'
.venv/bin/python -m unittest discover -s tests -p 'test_semantic_segmentation_ml_articles.py'
.venv/bin/python scripts/render-semantic-example.py
```

原准备阶段的算术脚本与输出保持，不被完整模型替换。U-Net完整模型与其他分割题仍未完成。
