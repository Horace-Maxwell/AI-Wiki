# U-Net 前向准备

`unet.py`为原创NumPy有效卷积U-Net小前向：2个收缩/扩张层级、2/4/8通道、64输入24输出；完整4级原空间拓扑另用缩减通道实际检查572→388。

```sh
.venv/bin/python editorial/pending-010/preflight-010j/unet.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010j -p 'test_unet.py'
```

6项检查通过，输出在 `output.txt`。转置算子使用2×2核、stride2、无padding，其矩阵确实等于对应步幅卷积的转置；不声称是真逆。裁剪要求对称整数边界，池化前要求偶数边长。

未实现边界权重、训练损失和全网络反向传播，尚无双语正文，不计入出版。待补范围与固定原始来源见 `docs/research/010-unet-forward-preparation.md`。本目录是可继续修改的预检，不是冻结稿。
