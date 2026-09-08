# 姿态估计计算准备

完整运行：

```sh
.venv/bin/python editorial/pending-010/preflight-010m/pose_geometry.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010m -p 'test_pose_geometry.py'
```

依赖：Python3.12.4、NumPy1.26.4。19项独立数值检查已通过；结果为 `output.json`。程序包含完整小CNN的一次训练更新，独立的真值方向场关联夹具，以及几何/评测算子。没有预训练模型、真实数据性能、完整OpenPose/HRNet或三维训练声明。

研究证据和精确差异见 [研究记录](../../../docs/research/010-pose-preparation.md) 与 [来源记录](../source-evidence-010m.json)。这里不是已发表文章，不能增加完成数量。
