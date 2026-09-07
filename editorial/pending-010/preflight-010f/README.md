# YOLO 数值预检

原创 NumPy 教学程序，尚未计入正式正文。原始方法、版本及实现边界见 [研究记录](../../../docs/research/010-yolo-preparation.md)。

在仓库根目录运行：

```sh
.venv/bin/python editorial/pending-010/preflight-010f/yolo.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010f -p 'test_yolo.py'
```

Python 3.12.4 / NumPy 1.26.4 下 13 项计算检查已实际通过；`output.txt` 是实际标准输出。测试用有限差分、独立手算和表示边界验证行为，不是完整网络训练、图像识别或性能复现。

`assign` 固定责任与 IoU 目标，`objective` 返回本地明确 SSE 的真梯度，`linear_head` 使用给定特征；它们不复刻 Darknet 的全部分支、扁平布局与 cost 日志。`decode_v3` 使用归一化 anchor 尺寸和独立 sigmoid 类别，处理所有实际提供的格子与 anchor，不包括训练或 NMS。原型尚未冻结；正式出版前需要绑定最终程序与文章，并继续保留预检范围。
