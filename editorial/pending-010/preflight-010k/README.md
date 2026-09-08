# 实例掩码计算准备（尚未出版）

所有程序为原创 NumPy 教学实现。来源的具体读取范围见 [研究记录](../../../docs/research/010-instance-mask-preparation.md) 和 [指纹](../source-evidence-010k.json)。没有执行 Torchvision、COCO 或原作者训练程序。

从仓库根目录运行：

```sh
.venv/bin/python editorial/pending-010/preflight-010k/mask_geometry_fixtures.py
.venv/bin/python editorial/pending-010/preflight-010k/mask_branch.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010k -p 'test_mask_branch.py'
.venv/bin/python editorial/pending-010/preflight-010k/instance_baseline.py
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010k -p 'test_instance_baseline.py'
```

实际环境 Python 3.12.4、NumPy 1.26.4；无需 PyTorch。`output.json` 是几何断言结果；`mask-branch-output.json` 是 176 参数分支一次更新的结果；`test-output.txt` 记录 17 项检查通过。文件尚未冻结，可以继续改进，后续变更必须重跑受影响检查。

`mask_geometry_fixtures.py` 是固定输入算术夹具，不是通用 RLE 编码器或评测库。`mask_branch.py` 提供平均 ROIAlign、固定框下的特征反传、完整小卷积掩码头与参数反传、GT 软目标投影和按类别选取的 BCE。默认模型输入特征、正框、身份与类别是给定的；没有生成候选框或训练 backbone。内部卷积仅服务本例参数结构，不是通用卷积 API。

局部约定：单张 HWC 特征，连续 XYXY 框，严格正宽高，正比例尺，有限数值，输出高宽为正整数；采样数只接受 -1（自适应）或正整数。支持图像范围之外的框并应用明确的原生 CPU 源码边界约定，不把该约定当成所有后端的行为。目标是二值 GT 图经插值得到的软值，不在训练前重新阈值化。本地标签为从 0 开始的前景通道，不能直接传 COCO category ID。

种子 0 演示完整梯度路径；种子 7 是真实检查中发现的 ReLU 截断反例，保留在测试中。小模型仅证明对应算术与梯度，没有实例分割基准准确率。完整正文、正式数据集评测和完整检测器仍未完成。

`instance_baseline.py` 是另一个主题的实现：阈值化、4/8 邻域分量与普通实例的单图单类别 AP。`instance-output.json` 保留桥接一个像素后前景 IoU 为 0.96、实例 AP50 为 0 的结果；`instance-test-output.txt` 为 13 项检查。AP 只有一个阈值，没有 crowd、忽略/面积设置或多图合并，不是完整 COCO AP。合计 30 项准备检查，仍不增加出版数。
