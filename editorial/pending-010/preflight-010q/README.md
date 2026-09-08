# 视频与动作：原创计算准备

两个独立完整小程序，仅需Python3.12与NumPy1.26.4。没有视频文件、模型权重、Faiss、PyTorch或上游脚本执行。

```sh
.venv/bin/python editorial/pending-010/preflight-010q/video_time.py
.venv/bin/python editorial/pending-010/preflight-010q/action_model.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010q -p 'test_*.py'
```

video-output.json与action-output.json保存实际输出；27项检查及文件指纹在validation.json。video_time处理时间采样与72参数注意力小核，action_model包含24参数像素3D分类器和单类时间AP。它们分别服务两篇文章，不把共享研究重复计题。

研究和限制见docs/research/010-video-action-preparation.md，原始资料19份指纹与8项首版历史见editorial/pending-010/source-evidence-010q.json。尚未写成双语正文或完成页面验收，不能增加已出版计数。
