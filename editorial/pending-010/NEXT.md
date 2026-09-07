# 第10批：3/50主题已发表

当前生成报告为453个双语主题、906篇正文、218条历史记录；前9批各50题，第10批已完成densenet、mobilenet、efficientnet三题的记录范围内检查。全版仍缺547主题、82历史记录、200篇实质论文导读，以及实验/项目深化和整版审查。

本组新增六项精确来源、三份完整小型NumPy程序及26项正式检查（8/9/9）。23项原型测试与正式检查重叠，不相加计为独立测试。原稿、代码、标准输出、元数据与SHA冻结于本目录三个主题子目录；正式版只在出版导航和长公式分行上有记录的排版变化。不要重跑临时作者、冻结或合入脚本覆盖已出版文件。

证据见[研究记录](../../docs/research/010-efficient-architectures.md)与[源文件指纹](source-evidence-010a.json)。源内容为限定读取，不把下载全文等同核读全文。MobileNet只讲V1/V2，后续版本仍需整版扩充；EfficientNet数量规划不是B0完整前向/训练。旧内容按fbe8d7c基线保全；976HTML/2,696公式、26项正文测试、最终浏览器组2.8秒通过，手机长公式改为分行并实际查看。详情在QA。

下一组：vision-transformers与swin-transformer，然后object-detection、rcnn、yolo、ssd、detr。ViT要覆盖patch/token/位置编码、编码器与数据规模条件；Swin必须真正计算窗口、移位/绕回掩码及层级合并，并用边界例验证。目前这两题没有本批新来源或作者稿。

先查本组准确SHA的CI，再继续上述队列；复用4323预览及4322静态测试服务，不新增标签。源码与正式测试均在仓库，临时路径不作为唯一交付。默认单代理。

## 先前研究准备记录（历史状态，非当前计数）

# 第10批：研究与预检中

出版进度以docs/coverage.json为准：前9批450主题/900正文。第10批清单在docs/batches/010.json，共50题，包含剩余33个视觉主题及17个NLP主题。这里没有新增正文或完成计数。

建议先5题：densenet、mobilenet、efficientnet、vision-transformers、swin-transformer，再object-detection、rcnn、yolo、ssd、detr等。先核其独立目标与原始方法，按来源重叠批量处理。不得把已有convolution、Transformer、残差/注意力基础或历史来源的局部读取当成完整新架构核验。

- DenseNet：区分跨层拼接、增长率、瓶颈与压缩；不等同Inception并行拼接或ResNet相加。
- MobileNet：区分v1深度可分离卷积、v2倒残差/线性瓶颈及后续版本；原始源已存在部分引用，但需检查新论点位置。
- EfficientNet：复合缩放约束、整数取整与B0基础架构；不把经验缩放当普适定理。
- ViT：patch/token/位置编码及完整编码器；沿用已核Transformer基础但解释图像数据、预训练条件和规模边界。
- Swin：窗口、移位窗口、掩码和层级合并；需要真实计算与绕回边界检查，不能用画格子冒充注意力。

已完成DenseNet两项方法来源的限定读取、表1目视核对及原创NumPy预检，7项测试通过；尚无新正文。详见[研究记录](../../docs/research/010-densenet-preparation.md)与`preflight-010a/`，来源范围、参数口径和一次手算测试修正均已记录。其余四个首组主题还未研究。开始前读AGENTS.md、规范索引、当前进度，确认上一提交实际CI及未提交文件；默认单代理。沿用README锁定环境；代码/图/翻译/来源逐项验证，再冻结与合入。不要重跑任何已出版批次脚本。
