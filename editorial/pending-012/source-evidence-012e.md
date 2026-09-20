# 012e：六个生成方法的研究与完整双语草稿

2026-09-20。基线efce6121113366bc28d74916053d95caa7478ca4；生产565主题/1130正文未改。六题十二篇written草稿、41公式对、24组解释习题、15项去重来源对象均在drafts-012e与settings-012e.json；尚未计算图、正式候选、冻结或出版。单AI作者编写和逐节核对，不是人工专家或独立同行审校。

## 来源、范围与借鉴

所有实际下载时间、URL、版本和SHA见page-downloads-012e、source-downloads-012e、page-methods-012e、page-methods-extra-012e、github-sources-012e、github-corrected-012e、github-trees-012e及github-files-012e的JSON。缓存/private/tmp/aiwiki-generation-012e；论文、上游源码及权重没有进入产品，也未执行上游代码。下载不等于阅读；下面与每个Source的双语note登记实际范围。

| 主题 | 主资料和版本 | 实际核读与未覆盖 |
|---|---|---|
| classifier-free-guidance | Ho/Salimans，2207.12598v1，2022-07-26；作者注明2021工作坊短版 | 第3节选段、算法1/2、式6、近似向量场非保守的限制；实看PDF第5页。没有采用图像性能数字或复现实验。LDM后来代码只作为s=w+1约定与批处理参考。 |
| latent-diffusion | Rombach等，2112.10752v2，2022-04-13；首投2021-12-20，CVPR2022 | 官方HTML第3.1—3.3节，感知/对抗压缩、KL/VQ变体、潜空间噪声目标、条件交叉注意力。未看完整PDF、补充目标或图像基准。正文按行向量重新推导Q/K/V维度并核源码，避免照抄排版中不一致的矩阵尺寸。 |
| diffusion-transformers | Peebles/Xie，2212.09748v2，2023-03-02；首投2022-12-19 | 官方HTML预备选段与3.2，patch、四种条件方式、adaLN-Zero、零初始化、2C输出；没有复现扩展趋势/FID。 |
| flow-matching | Lipman等，2210.02747v2，2023-02-08；首投2022-10-06 | 官方HTML第3—4节选定构造、定理1—3陈述、式20—23及条件高斯OT意义；未核完整附录证明。FM/CFM梯度相同不等于数值损失相同；正sigma_min端点是平滑分布。 |
| rectified-flow | Liu/Gong/Liu，2209.03003v1，2022-09-07 | 第2.1节/算法1、定义3.1—3.4、定理3.3/3.5及边缘保持论证、3.7陈述；实看PDF第13页。没有声称完整审查所有输运/收敛证明，尤其不把非增凸成本叫成任意高维全局OT最优。 |
| consistency-models | Song/Dhariwal/Chen/Sutskever，2303.01469v1，2023-03-02 | 官方HTML第2—5节选段，边界、skip、算法1—3、CD/EMA/CT目标、定理1/2条件。CT共享噪声对不自动是同一ODE轨迹，有限步目标不宣称严格相同；未读完整附录或后续改进版。 |

DiT、Flow Matching与Consistency的PDF未通过既有有界下载检查，保留失败，不具体断言HTTP错误或访问限制；同版本官方HTML成功。LDM摘要注明PDF较大，本轮直接使用HTML。extract-research-math.py是新通用离线阅读工具，保留HTML math的TeX alttext并去掉重复呈现，不执行页面脚本。原HTML与原抽取文本均保留，不能把转换结果称为视觉PDF核验。实际PDF实看仅CFG5与Rectified13两页。

## 固定作者实现与许可边界

- CompVis/latent-diffusion：a506df5756472e2ebaf9078affdde2c4f1502cd4，2022-07-26。ddim.py165—177行的双分支、s约定；ddpm.py478—507、542—550、706—713行的std缩放、冻结首阶段及编码/逆缩放；attention.py152—191行的Q/K/V来源、多头排列、softmax和值乘积。MIT全文已读；只参考。
- facebookresearch/DiT：ed81ce2229091fd4ecc9a223645f95cf379d582b，2023-06-02。models.py101—143、204—217、250—268行：六调制向量、两个门控残差、输出头、零初始化、默认只引导三个通道的复现细节。CC BY-NC4.0只核标题/开头，非完整许可审计；未读取第三方Attention依赖实现。
- facebookresearch/flow_matching：11568d37f8d5a080e12aa7b5305d9c35ae07d136，2026-01-05，早于事实截点。affine.py57—93行与scheduler.py104—118行：仿射路径/导数、CondOT零底限。明确它是后续维护库，不冒充2022原实现。CC BY-NC4.0仅读标题/开头。
- gnobitab/RectifiedFlow：5a1fd4dd3ea7db764ce370a84ce35f9c8b15fde6，2024-06-20。losses.py70—124行原始/reflow配对、时间策略、速度目标与蒸馏选项；sde_lib.py75—106行epsilon偏移Euler及高斯起点。只发现根README，未确认根许可证，不主张复用许可。最初误写gnob/RectifiedFlow得到404，原失败保留；通过作者官方GitHub搜索核准gnobitab后重新取得，不覆盖旧报告。
- openai/consistency_models：e32b69ee436d518377db86fb2127a3972d0d8716，2023-08-12。cm/karras_diffusion.py68—79及106—240行：边界缩放、教师Heun/无教师共享噪声Euler、detach目标与损失度量。MIT全文已读；不执行上游训练。

## 原创计算与逐节双语检查

| 主题 | 实现及实际检查 | 双语检查重点 |
|---|---|---|
| CFG | 固定噪声级双高斯精确score、归一化倾斜密度与求积；8算法测试 | 2021短版/2022预印本；空条件只替换条件；s与w；精确固定时刻密度不冒充全采样边缘；相同六公式/四答案；负半轴质量只报近似。 |
| LDM | 总体PCA编解码、标量缩放、精确高斯潜链与cross-attention；8测试 | 64空间位置比≠48标量比≠速度；.1重建损失；平均方差一不等于白化；不可逆编解码不能套普通图像似然；六公式/四答案。 |
| DiT | 真实patch/单头注意力/adaLN门控/FFN/双通道排列，冻结特征只训练16读出参数；8测试 | 替换骨干不等于自回归；N变4倍而pairs变16倍；零门控/零头区分；第二通道是未训练对照，不是预测零方差；六公式/四答案。 |
| FM | 17时间×2系数、总体条件回归34参数、RK4与时间插值；9测试 | CFM/FM损失常数但同梯度；sigma_min=.1导致方差.5而非.49；拟合达最优后仍有.00246插值误差；条件OT不保证全局边缘OT；八公式/四答案。 |
| RF | 两高斯总体条件速度、独立加权最小二乘、Euler与精确reflow耦合；8测试 | 同端点不等于同中间边缘；5.36→4.16成本非一般全局最优；原场一步塌缩/重整后一步精确；可整流/解唯一限定；七公式/四答案。 |
| CM | 九时间级、固定边界与16在线参数、停止EMA目标、精确/Euler教师；11测试 | 同轨迹一致性≠任意共享噪声对；CD与CT分开；目标停止梯度；近零损失仍方差.2898；epsilon端点.37≠数据.36；八公式/四答案。 |

共52项独立算法检查，包含全部66个训练参数有限差分（DiT16、FM34、CM16）；其余三个模型使用解析或加权最小二乘，不冒称训练了神经网络。正文嵌入完整程序，配套24项结构、双语公式/引用、实际stdout及导航检查，共76项实际MDX检查。十二篇生产schema、MDX/KaTeX、正文表达式和固定套话规则通过，六份别名通过。公式、程序、数值、限制、引用及四题解释答案逐节对照；相等式自动检查不替代语义核读。

每题都有独立可计算反例、明确前置概念、定义与假设、关键推导、复杂度、完整原创程序、实验和四类练习。趣味来自可预测的失败及方法选择，没有虚构轶事或励志套话；教读者分辨压缩、统计目标、网络、求解器与教师，而不把程序运行成功叫成行业能力。

## 修订与当前有效证据

初始52测试有1失败/1错误：PCA正交矩阵零位置仅有1.94e-16浮点偏差，设置1e-14绝对容差；DiT审读发现整块拼接两头与逐像素通道排列不符，新增显式交错decode_heads并检查噪声/零对照通道。原程序、stdout和测试在preflight-revisions-012e/initial-checks；没有换数据或种子掩盖失败。

初始MDX/字面正文检查因一致性篇未转义的tn<tn+1被识别为JSX而失败；双语改为相同inline KaTeX，不改论点/数字/程序或41显示公式。原四份稿和SHA见draft-revisions-012e/consistency-inline-inequality。当前采用draft-validation-012e-reviewed、schema/prose/mdx/literal的reviewed报告与aliases-initial；原报告保留。

采用通用assemble-article-drafts.py、check-draft-group.py，后续小组直接传settings与目录，不再逐组复制同构检查器。settings-012e.json为本组配置唯一来源，已组装稿不重跑覆盖。尚待24计算SVG、正式路径候选（包含TypeScript重复键检查）、通过后冻结、最终构建与文章页面验收。当前不增加出版计数，不刷新前轮审校，也不重建未改生产站点。
