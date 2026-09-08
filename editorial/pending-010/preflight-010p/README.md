# 图像检索的计算准备

这是原创教学代码和独立检查，尚非已出版正文。仅需Python3.12与NumPy1.26.4，不需要Faiss、PyTorch、模型权重或外部图像。

在仓库根目录运行：

```sh
.venv/bin/python editorial/pending-010/preflight-010p/image_retrieval.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010p -p 'test_image_retrieval.py'
```

18项计算检查的实际执行及文件指纹见validation.json；输出见output.json。来源核读见docs/research/010-image-retrieval-preparation.md与editorial/pending-010/source-evidence-010p.json。保存的是原始像素反例及给定特征的14参数聚合层，不是完整CNN训练、Faiss实现或真实检索基准。尚无冻结稿/正式出版器，不能计入已完成主题。
