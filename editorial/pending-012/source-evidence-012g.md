# 012g：视频、对齐、评测、合成、记忆与多头注意力

2026-09-20，单AI作者。以下为实际限定方法阅读，不是全论文审校或上游复现。当前生产577主题/1154正文保持；本组尚无出版记录。十二份PDF（含两份用于版本比较的早稿）、六仓库README/许可证、八方法源码已缓存到/private/tmp/aiwiki-generation-evaluation-012g，原材料不进入Git，不执行上游程序。下载报告与版本输入在本目录，下载不等于阅读。

## 实际阅读与版本界限

| 主题 | 原始来源与读取范围 | 借鉴点、差异与限制 |
|---|---|---|
| video-generation | Ho等Video Diffusion Models，arXiv2204.03458v1，2022-04-07；§3及§3.1开头，实看PDF3；Unterthiner等FVD arXiv1812.01717v1，2018-12-03，§2及I3D段，实看PDF2 | 空间1×3×3卷积、分解空间/时间注意力及时间相对位置；独立图像训练通过时间注意力对角mask。延长视频需要条件生成；没有核完新梯度采样式，不复制该算法。FVD是在视频特征上的Gaussian矩距离；不能把玩具像素统计叫FVD。 |
| multimodal-alignment | ImageBind CVPR2023，§3.1—3.3及§4冻结设置选段，实看PDF3；复用012f已核CLIP方法范围 | 图像中心配对、对称InfoNCE、六模态共享表示、冻结图像/文字编码器。未见模态配对的成功是作者经验观察，不是对齐传递性普遍定理。固定发布模型有模态归一化后缩放，不可把所有返回嵌入都说成单位范数。 |
| generative-evaluation | TTUR arXiv1706.08500v1（2017-06-26）Performance Measure与式8，实看PDF6；Sajjadi等NeurIPS2018 PRD §3.2—3.4及§4开头，实看PDF5 | FID比较固定Inception特征前两阶矩；PRD的α/β为可共享分布质量而非分类阈值。λ=1给1−TV；相同支持仍可有不同质量分配。v1 TTUR正文标题无Local、作者含Günter Klambauer，共六位，与后来元数据不同；引用以固定PDF为准。未读TTUR收敛证明，不能借此宣称任意GAN收敛。 |
| synthetic-data-generation | CTGAN arXiv1907.00503v2（2019-10-28）§4.2—4.3，实看PDF3/4；Self-Instruct ACL2023 §2.1—2.3及§3.3开头，实看PDF4 | CTGAN模式内归一化、条件列采样和目标混合先验。初稿v1仍称TGAN，改用v2命名，不混版。Self-Instruct有人工种子、生成/任务分类/实例/过滤；ROUGE去重不是正确性认证，论文作者抽检仍有错误。不执行生成API，不使用现成生成数据集。 |
| generative-memorization | Secret Sharer USENIX2019 §3人工canary说明、§4.2及§4.3开头，实看PDF6；Carlini等Diffusion Extraction arXiv2301.13188v1（2023-01-30）§4.1及§4.2开头，实看PDF4 | exposure=log2候选总数−log2排名，依赖指定随机空间；原定义≤计入所有同分项，不擅自将tie当rank1。抽取是模型输出近训练样本的有限定义，不等于一般隐私/法律结论。只做虚构canary与合成点，不抽取真实个人数据。 |
| multihead-attention | Attention Is All You Need v1与v5方法比较，正式采用v5（2017-12-06）§3.2.1—3.2.3，实看PDF4/5；Annotated Transformer固定方法实现 | v1公式只写Concat，v5明确输出投影W^O及维度，不能把后版公式冒充早稿逐字内容。多头分别投影、分别softmax、拼接再投影；固定总宽度时算力阶不必乘头数，但注意力矩阵存储含头数。原文与固定代码的mask习惯不同于本例的输入校验。 |

source-visual-reading-012g.json绑定实际查看的十二页。其余页仅有缓存或选段文本，不声称全部看过。最终正文需要每篇至少两项有效Source，论文和其另一下载地址不重复计来源。

## 固定GitHub方法读取

以下提交均由截止2026-09-04查询得到；取得日期为2026-09-20，不意味着原论文同时发布的原始实现。

- google-research/google-research @932d4685e23f671b9e8c2abc72dd228ba5ff9252（2026-09-03）：frechet_video_distance.py34—55、65—88、125—146。输入缩放到[-1,1]、I3D Kinetics400的Mean节点、TFGAN激活距离。只作方法参考，未加载网络。Apache2仅看标题/开头。
- facebookresearch/ImageBind @53680b02d7e37b19b124fa37bae4b6c98c38f5be（2025-11-21）：imagebind_model.py418—470，模态后处理及调用顺序。固定LICENSE标题为CC Attribution-NonCommercial-ShareAlike4.0；README网页曾简写CC-BY-NC，不以摘要取代实际许可。仅看许可开头，不复制代码/权重。
- bioinf-jku/TTUR @ec6561000644ef798b4a358846b1aee481332045（2025-12-14）：fid.py109—162，Gaussian矩、sqrtm、近奇异回退、复数容差。Apache2仅看开头；本例另写实对称PSD平方根，不复制实现。
- sdv-dev/CTGAN @21175b9f68bf781f29bf6716cd9ea18e681ee4a1（2026-08-10）：data_sampler.py54—139，实际log(count+1)及条件采样。sample_original_condvec虽然docstring声称原频率，却复用初始化保存的概率表；log_frequency=True时该表已取log。未追完整调用路径，不宣称整个当前库必然有某种输出分布。本例显式保留原先验与训练条件分布。LICENSE为Business Source License1.1，仅读头部参数/用途条款，不能当MIT。
- yizhongw/self-instruct @0b26ccaa415992100fa32df62d41b994cf928e23（2023-03-27）：bootstrap_instructions.py190—207，ROUGE-L筛选用max>0.7拒绝；论文说新条目需<0.7，恰等于阈值时有表述/实现边界差异。只描述一般去相似，不复刻其判等细节。Apache2仅看开头。
- harvardnlp/annotated-transformer @debc9fd747bb2123160a98046ad1c2d4da44a567（2022-05-02）：the_annotated_transformer.py519—530、589—630，四个线性变换、转置拼接和mask。代码用-1e9，全masked行不会自动报错；本例明确拒绝无合法key的行。MIT许可全文已看，仍原创编写，不复制上游代码。

ctgan/data_transformer.py、self_instruct/generate_instances.py仅缓存并定位，尚未实读方法，不计核读Source。六仓库README仅检索发现/缓存，不冒称全读。无上游训练、数据再分发或未确认许可材料进入产品。

## 原创实现方向

六个自包含NumPy程序分别验证序列条件、秩不足对齐、分布评测、合成训练/真实留出差异、有限canary排名和多头投影。使用小型可独立解的模型，保留非神经/非自然数据的边界；每个实验的数值与复杂度须实际运行后才写入正文。不得把这份研究记录计入正文或200篇论文导读。
