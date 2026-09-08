# OCR计算准备

```sh
.venv/bin/python editorial/pending-010/preflight-010o/ocr_sequence.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010o -p 'test_ocr_sequence.py'
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010o -p 'test_ocr_drafts.py'
```

Python3.12.4、NumPy1.26.4。20项数值检查、23项正文程序与双语检查通过。93参数完整小CNN/BiRNN/CTC，只有原创合成字形；无检测器、布局解析、语言模型或上游模型性能声明。真实输出在 `output.json`。

[研究记录](../../../docs/research/010-ocr-preparation.md)保留原文/固定版本读取范围、重复字符与解码反例、CTC前后向约定和待完成事项。当前仍为written初稿，不增加正式出版计数。
