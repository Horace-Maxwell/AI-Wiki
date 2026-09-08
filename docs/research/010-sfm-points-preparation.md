# SfM 与点云学习：研究和初稿准备

日期 2026-09-08；事实截点 2026-09-04。对应独立主题 `structure-from-motion` 与 `point-clouds`，本记录涉及要求 R02、R03、R04、R05、R06、R17、R19。正式数量未增加：SfM 是程序准备，点云是两语完整初稿；两者都未获得本批最终出版审校。

程序、原始输出和 53 项检查在 [preflight-010t](../../editorial/pending-010/preflight-010t/README.md)。点云稿见 [中文](../../editorial/pending-010/point-clouds/zh.mdx)、[英文](../../editorial/pending-010/point-clouds/en.mdx) 与 [元数据](../../editorial/pending-010/point-clouds/metadata.json)。PDF、代码版本、SHA、读取范围及限制保存在 [来源证据](../../editorial/pending-010/source-evidence-010t.json)。不把下载日志中的“已下载”提升为“全文已读”。

## 主题—来源—借鉴点—缺口

| 主题 | 原始资料及核读范围 | 本稿用途 | 明确未覆盖 |
|---|---|---|---|
| SfM | [Structure-from-Motion Revisited](https://openaccess.thecvf.com/content_cvpr_2016/papers/Schonberger_Structure-From-Motion_Revisited_CVPR_2016_paper.pdf)，物理页 2—5 | 特征匹配、几何验证、初始化、注册、三角化、BA 的分工；说明系统不只有最小二乘 | 未复现完整图像前端、原论文 Cauchy 局部 BA、同态模型选择或榜单 |
| SfM | [Bundle Adjustment — A Modern Synthesis](https://lear.inrialpes.fr/people/triggs/pubs/Triggs-va99.pdf)，物理页 21—22、36—37 | 点块 Schur 消元、规范自由度、相似变换与坐标选择 | 其他章节、Brown 优先权和出版精确日期未独立核验；不照搬未知假设下的复杂度 |
| SfM | [COLMAP 固定 Rigid3d 代码](https://github.com/colmap/colmap/blob/dbb4168000fa56bb93bfd978deea4346c55e7a45/src/colmap/geometry/rigid3.h)，40—71、111—128 行 | 世界/相机坐标变换及逆变换约定对照 | `bundle_adjustment.cc` 已下载但未完整核读；不据此声称掌握当前优化器实现或执行过它 |
| 点云 | [PointNet](https://openaccess.thecvf.com/content_cvpr_2017/papers/Qi_PointNet_Deep_Learning_CVPR_2017_paper.pdf)，物理页 3—5 | 共享点特征、最大池化、分类/分割、软对齐、理论条件 | 补充证明、完整 T-net、原训练及基准未复现 |
| 点云 | [PointNet++ v1](https://arxiv.org/pdf/1706.02413v1)，物理页 2—5 | FPS/球查询、局部层级、MSG/MRG、特征传播 | 不把密度适应报告写成任意采样保证；教学程序未实现层级与插值 |
| 点云 | [DGCNN v1](https://arxiv.org/pdf/1801.07829v1)，物理页 3—6 | 中心与差值边特征、对称邻居聚合、逐层特征空间图更新 | 后续版本和完整训练/实验未复现；tanh EdgeConv 为原创教学选择 |
| 点云 | PointNet、PointNet++ 四个固定代码文件，范围在来源清单 | 核对变换头、正则项、FPS 起点、球查询截断与填充的具体约定 | 原项目未执行；只读许可证头部，且没有复制其实现或分发 PDF 原文 |

## 影响教学与实现的具体发现

SfM 采用世界到相机的 `q=RX+t`。2016 COLMAP 论文第 5 页的投影写法使用另一套 R/t 解释，不能直接把相机中心当成此处 t。左侧位姿更新在一阶上同时旋转 `RX` 与 t，因此旋转雅可比包含整个 q；只用 `RX` 会漏项。教学程序对这一错误形式有反例检查。

八点归一化初值与 essential 流形投影，是本程序的明确选择，不是 COLMAP 的五点最小求解器；没有声称复刻 Hartley 全部原算法。第三相机是非最小校准 DLT，没有 robust PnP。重投影采用已有观测，缺失成对 NaN 被排除而不是填零；强制参考相机与单位基线只选择尺度规范，不恢复米制长度。点块 Schur 独立解对照证实代数正确，但密集 J/H 的教学实现不提供稀疏系统的规模收益。

PointNet 的通用逼近结论有域、连续性、固定点数和足够宽度等条件；关键子集保留固定特征最大值，不保证任意离群点无害。重复已归一化行与重复原始点后重新求均值，是两个不同实验。模型的分类与分割导数、最大池化并列次梯度以及该预处理反例都已检查。

PointNet++ 固定 FPS 从下标零开始；固定球查询保留输入中最先命中的若干点。教学实现说明这些顺序依赖，并明确重复点和空组采用的不同规则。DGCNN 的中心项一般破坏共同平移不变性；邻居图是离散选择，只有远离切换边界才可以对当前图作通常的局部求导。检查同时包含固定图与邻居保持不变时的重新建图。

PointNet 上游使用 `tf.nn.l2_loss`，其[官方定义](https://www.tensorflow.org/api_docs/python/tf/nn/l2_loss)是平方和的一半；本文独立正交诊断不带二分之一，导数系数与之对应。零正交惩罚仍允许行列式为 −1 的反射，不等同于 SO(3) 约束或旋转不变性。没有把该诊断混称为训练程序中的 T-net。

DGCNN 原始日期核验纠正了初稿：官方 v1 首次提交是 **2018-01-24 01:14:04 UTC**，不是草稿先写的 1 月 23 日。PointNet、PointNet++ 首次提交分别为 2016-12-02 和 2017-06-07。这些是 arXiv 提交日，不是会议举行日；本批暂未新增时间线对象。

## 结果与下一步

SfM 26 项计算检查通过；点云 23 项计算检查及 4 项稿件检查通过。点云稿两语含相同的 14 个展示公式、完整程序、真实输出、四道解释题和 11 个限定来源对象；MDX/KaTeX 编译通过，尚未声称实际页面或插图验收。

点云的 16 个留出物体上，模型与坐标方差基线分类准确率都为 1.0；逐点标签为 351/384 正确，不能与分类分数混为一谈。将这项结果写清有助于读者理解非 AI 基线和评测条件，比让教学神经网络“赢”更重要。正式文章需要配套计算图与实际页面检查，再进行双语复读、冻结、注册及构建验收。SfM 的两语正文、图示和出版流程继续推进。

待补的 SfM 原始资料可从已发现的 Hartley 1997 原文镜像和相应官方元数据继续核读；Tomasi 作者目录返回 403、PMC 文章遇到访问检查、Hartley 动态目录未展示实际文献，均不标为已读。不把暂存 PDF 或搜索摘要当成解决了这些缺口。
