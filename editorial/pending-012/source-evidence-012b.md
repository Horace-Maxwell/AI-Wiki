# 012b：VQ-VAE、GAN、训练稳定性与WGAN

2026-09-13；单一AI作者的限定来源核读与原创计算自查，不是人工或独立同行评审。基线 b6f851d139ae1ac463433615fb808655364d26b6。生产仍554主题/1108篇。本阶段四原型不算正文、论文导读或正式审校。

| 主题 | 独立问题 | 来源与借鉴点 | 尚缺工作 |
|---|---|---|---|
| vqvae | 离散码怎么训练，ST究竟在求什么梯度？ | VQ-VAE v2§3.1–3.3；固定Sonnet量化器和notebook损失 | 双语正文、习题、图、生产候选 |
| gans | 两个模型怎样从样本学分布，最优判别器结论有何前提？ | 原GAN v1§3、§4.1、§4.2；收敛论文§2.2说明理论范围 | 同上；有限分布诊断不能替代连续生成器 |
| gan-training | 为什么双方都改进时还会绕圈，何时阻尼有帮助？ | 原GAN§3非饱和目标；Mescheder等§2.2、§3.3 | 同上；局部二维例不能冒充一般保证 |
| wgan | 运输距离、critic容量与Lipschitz约束分别起什么作用？ | WGAN v3§2/3选段；WGAN-GP v1§3/4；固定作者代码 | 同上；不声称图像训练复现 |

## 论文与读取范围

所有PDF/网页的URL、版本、访问时间和内容SHA在source-downloads-012b*.json、page-downloads-012b.json以及research-inputs-012b/reuse.json；缓存是原始材料，不等于全文已读。

- [Neural Discrete Representation Learning](https://arxiv.org/abs/1711.00937v2)，Aäron van den Oord、Oriol Vinyals、Koray Kavukcuoglu。首投2017-11-02，所读v2为2018-05-30。核读§3.1–3.3选定编码/训练/先验段，实看PDF第4页：最近码、ST梯度路由、codebook/commitment、均匀先验常数KL、β尺度和EMA并未用于文中实验。式3印作正log p加平方惩罚，本项目采用一致的最小化NLL/正MSE约定，并由Sonnet实际正重建误差加VQ损失交叉核对，不照搬混合符号。第4页底部“其他码概率应低”的作者解释不当作已证明的任意模型结论；未核全实验或附录EMA。
- [Generative Adversarial Nets](https://arxiv.org/abs/1406.2661v1)，Goodfellow等，2014-06-10。复用011o完全同SHA文件，新增实际阅读§3目标/交替训练/非饱和段、§4.1最优D及JS推导、§4.2 Proposition2和参数模型限制。实看第5页定理与证明。理想分布空间、足够容量、每轮最优D与足够小更新的条件不能省略；不是有限神经SGD保证。未复现实验，图像基准分数不进入本阶段结果。
- [Wasserstein GAN](https://arxiv.org/abs/1701.07875v3)，Martin Arjovsky、Soumith Chintala、Léon Bottou。首投2017-01-26，所读v3为2017-12-06。核读§2运输定义/平行线例、§3对偶/K尺度/参数族/定理3条件/裁切和算法选段；实看第7页。紧参数集合对固定网络给出某个K，不保证K=1；弱critic和未优化critic的期望差不等于真距离。未核附录证明，未作所有版本差异比较。
- [Improved Training of Wasserstein GANs](https://arxiv.org/abs/1704.00028v1)，Ishaan Gulrajani等；明确读2017-03-31的v1，不用最新v3日期冒充读取版本。核读§3裁切问题、Algorithm1及§4软梯度惩罚、线性插值采样、λ、critic无batch normalization的理由。实看第5页公式3及算法。λ有限且仅采样点受罚，不能宣称全局硬约束。文中默认λ10；所读固定toy代码为.1，分别记录。未核全文实验/附录，也不将作者大λ解释升级为本项目定理。
- [Which Training Methods for GANs do actually Converge?](https://proceedings.mlr.press/v80/mescheder18a.html)，Lars Mescheder、Andreas Geiger、Sebastian Nowozin，ICML2018，PMLR80:3481–3490。正式PDF：https://proceedings.mlr.press/v80/mescheder18a/mescheder18a.pdf 。核读§2.2 Dirac分布/线性D、旋转及假设限制；§3.3零中心惩罚。实看第6页式7/8与“小到足够的学习率”条件；未读补充材料、完整一般收敛证明或复现实验。

实际视觉核读合计五页：vqvae-v2-p4、gan-v1-p5、wgan-v3-p7、wgan-gp-v1-p5、gan-convergence-2018-p6。其他已渲染PNG未计作实看；曾四图一起返回导致上下文截断的一次不计。均为原论文公式核读，不是产品视觉验收。

## 固定GitHub阅读与许可

SHA、路径、文件哈希见github-sources/trees/files-012b.json。只读取和参考，未运行上游脚本、复制代码或图片进入产品，未下载模型权重。以下实现比所读论文晚，不能当作原实验逐行记录。

- [google-deepmind/sonnet](https://github.com/google-deepmind/sonnet/tree/4a3bae0fe2837f68ef74025952ded3074e20592a)，2026-07-07提交。实际读sonnet/src/nets/vqvae.py第95–130行量化、两种stop-gradient项、ST与perplexity；examples/vqvae_example.ipynb第9单元VQVAEModel完整方法：归一化正MSE加VQ损失。第11单元部分训练配置显示EMA示例，非原论文实验。根许可证头识别Apache2.0，仅核头部；不声称完成逐条许可审查。无代码复制，仍链接参考。
- [martinarjovsky/WassersteinGAN](https://github.com/martinarjovsky/WassersteinGAN/tree/f7a01e82007ea408647c451b9e1c8f1932a3db67)，2018-12-26提交。实际读main.py第150–225行：RMSProp/可选Adam、早期/每500轮100次critic、裁切在optimizer.step之前、冻结G样本和D参数。其符号实现可用负critic重命名对照本文最大化Ereal−Efake约定；未将它称为与论文伪码时序完全相同。根BSD3条款全文已读，仅借鉴训练组织。
- [igul222/improved_wgan_training](https://github.com/igul222/improved_wgan_training/tree/fa66c574a54c4916d27c55441d33753dcc78f6bc)，2017-06-22提交。实际读gan_toy.py第20–90行：toy λ=.1、5critic、fake−real、G负fake、插值与输入梯度范数平方惩罚。根MIT全文已读。不把toy参数写成论文统一默认10，也不把文件检索命中当作完整训练循环核读。

## 原创原型与质量检查

四个独立模型与推导见[preflight-012b/derivations.md](preflight-012b/derivations.md)。64项测试覆盖七参数ST surrogate差分、真实硬量化导数反例、GAN全部D/G参数差分、JS恒等式、二维游戏的独立矩阵不变量、原始耦合/对偶一致性、全支持Lipschitz证书和软GP反例；边界与错误输入也实际执行。

初次64项中极大正logit的补概率测试失败，旧实现1-sigmoid舍入成零。改成稳定补概率，保留原程序、初始报告和哈希；修正版64项通过。随后对照正式题名“GAN训练与模式坍塌”补上有限模式诊断：真实样本支持内的质量、总体覆盖率、有限抽样漏掉稀有模式的概率，以及冻结D的集中式最优响应；新增4项，当前68项全部通过。扩展前版本和64项报告在before-mode-coverage保留；四程序当前stdout JSON已保存。没有改容差、删测试或改变数学目标。

这次扩展实际增读原GAN§6开头G训练过多导致多z映射同x的说明，以及WGAN§3末尾固定D最优G集中于最高分点的段落。论文“critic训练到最优”的解释不转写成有限网络/有限更新永不坍塌的保证。两模式例中所有生成样本都可在真实支持内，但仅覆盖一半模式；q=[.99,.01]虽总体有两个模式，16次抽样仍有.99^16≈.851458概率漏掉第二模式。这是已知标签的离散教学诊断，不冒充图像质量评测。

结果是限定合成模型的计算检查，尚无正文、图、正式Source登记或冻结。当前阶段无需重建网站或开启预览标签。
