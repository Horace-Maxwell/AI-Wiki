# 视觉增强与鲁棒性数值准备（010x）

两个独立完整NumPy程序，各330参数，尚未编写对应百科正文。程序、数据、假设和来源范围见 [研究记录](../../../docs/research/010-vision-augmentation-preparation.md)。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010x -p 'test_*.py'
.venv/bin/python editorial/pending-010/preflight-010x/visual_augmentation.py
.venv/bin/python editorial/pending-010/preflight-010x/vision_robustness.py
```

有限差分辅助函数在test_visual_augmentation.py，另一测试按模块只导入该函数；两教学程序本身无需互相导入。当前32项（16+16）检查通过，仍需最终正文、双语、图示和生产检查。

augmentation-output-initial.json保留增加旋转评测之前的结果；原字段不变。robustness-output-initial.json保留原先可能把对象移出画面的序列评测，不能冒充当前有效序列结果。最终序列改从居中seed47图生成，并检查每帧仍有至少三个明亮条纹像素。其它评测数据与模型未因此调整。

不将自定义增强池称为原论文复现；不将自定义三类三强度指标称为ImageNet-C；不将有限攻击搜索称为证书。后续不能为了每种增强都赢而调换测试种子。
