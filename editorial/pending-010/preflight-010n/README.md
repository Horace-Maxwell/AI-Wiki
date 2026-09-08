# 人脸识别计算准备

```sh
.venv/bin/python editorial/pending-010/preflight-010n/face_embedding.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010n -p 'test_face_embedding.py'
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010n -p 'test_face_drafts.py'
```

Python3.12.4、NumPy1.26.4。19项数值检查、22项正文程序/双语检查已通过。64参数完整小CNN使用合成图案；图库、阈值与误报是独立分数夹具，不是实际人脸性能。

精确读取范围、实现边界和未完成工作见 [研究记录](../../../docs/research/010-face-preparation.md)。这不是已发表文章，不增加完成计数。
