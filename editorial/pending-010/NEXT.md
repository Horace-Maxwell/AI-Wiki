# 第10批：尚未写作

出版进度以docs/coverage.json为准：前9批450主题/900正文。第10批清单在docs/batches/010.json，共50题，包含剩余33个视觉主题及17个NLP主题。这里没有新增正文或完成计数。

建议先5题：densenet、mobilenet、efficientnet、vision-transformers、swin-transformer，再object-detection、rcnn、yolo、ssd、detr等。先核其独立目标与原始方法，按来源重叠批量处理。不得把已有convolution、Transformer、残差/注意力基础或历史来源的局部读取当成完整新架构核验。

- DenseNet：区分跨层拼接、增长率、瓶颈与压缩；不等同Inception并行拼接或ResNet相加。
- MobileNet：区分v1深度可分离卷积、v2倒残差/线性瓶颈及后续版本；原始源已存在部分引用，但需检查新论点位置。
- EfficientNet：复合缩放约束、整数取整与B0基础架构；不把经验缩放当普适定理。
- ViT：patch/token/位置编码及完整编码器；沿用已核Transformer基础但解释图像数据、预训练条件和规模边界。
- Swin：窗口、移位窗口、掩码和层级合并；需要真实计算与绕回边界检查，不能用画格子冒充注意力。

当前仅为待研究安排，没有取得本批新来源或作者稿。开始前读AGENTS.md、规范索引、当前进度，确认上一提交实际CI及未提交文件；默认单代理。沿用README锁定环境；代码/图/翻译/来源逐项验证，再冻结与合入。不要重跑任何已出版批次脚本。
