# U-Net完整小模型预检

现已增加完整反向传播、不同实例边界权重、加权负对数损失及全部参数一步更新。默认64输入24输出、两层级、2/4/8通道、13卷积层、1886参数；目标裁20像素边缘。输出见output.txt，16项数值检查实际通过。

```sh
.venv/bin/python editorial/pending-010/preflight-010j/unet.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010j -p 'test_unet.py'
.venv/bin/python -m unittest discover -s tests -p 'test_unet_ml_articles.py'
.venv/bin/python scripts/render-unet-example.py
```

正式测试提取正式正文代码，16项计算加1项双语结构共17项；还对照图示data.json的实际trace。原6项检查包含在16项中，不重复计数。完整一层网络逐参数/逐输入有限差分、两层联合方向导数、权重图独立边界点枚举及完整损失下降已核。没有原实验数据/增强/dropout/高动量训练的复现主张。

初次一次性出版器未识别无空格main guard，漏插双语结构测试；已在tests/正式入口补入并实际运行17项。冻结的初始16项测试审计副本不覆盖，差异有单独纠错记录。当前目录仍是预检源，正式原稿冻结于同批unet/。

## 前一阶段（保留原记录）

# U-Net 前向准备

`unet.py`为原创NumPy有效卷积U-Net小前向：2个收缩/扩张层级、2/4/8通道、64输入24输出；完整4级原空间拓扑另用缩减通道实际检查572→388。

```sh
.venv/bin/python editorial/pending-010/preflight-010j/unet.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010j -p 'test_unet.py'
```

6项检查通过，输出在 `output.txt`。转置算子使用2×2核、stride2、无padding，其矩阵确实等于对应步幅卷积的转置；不声称是真逆。裁剪要求对称整数边界，池化前要求偶数边长。

未实现边界权重、训练损失和全网络反向传播，尚无双语正文，不计入出版。待补范围与固定原始来源见 `docs/research/010-unet-forward-preparation.md`。本目录是可继续修改的预检，不是冻结稿。
