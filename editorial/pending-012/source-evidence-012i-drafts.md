# 012i 七题十四篇完整双语稿

2026-09-20，单AI作者逐篇组织及核读，不是独立人工审校。七题共42公式对、28解释习题对、8去重Source（4新增、4精确复用）。未作图、冻结或出版，生产仍589主题/1178正文。早期首三题、四题记录是阶段证据，未覆盖；当前报告为draft-validation-012i-reviewed.json与checkpoint-012i-drafts.json。

编码解码、GPT、T5及目标比较四题的逐篇论点/公式/数值/双语检查见source-evidence-012i-written-four.md及source-evidence-012i-first-three.md，本次四题原正文未改；全七题实际MDX检查仍重新执行，不把阶段30/40检查相加为独立新增数量。三个新稿同样按六锚点、六显示式及四解释习题写成完整正文。

## 三个后续主题的实质核对

- BERT：原始3.1选中15%、条件分支80/10/10及NSP50/50，5.1/Table5与RoBERTa4.2范围分开。embedding三项相加，segment不是attention mask；预测标签始终原token。随机分支能与原token相同，toy V10选中后不变.11、全eligible期望.0165、显式mask期望.12。Bernoulli选择不是原generator舍入，短样本不保证15%；−1是本地忽略标签，不宣称框架默认值。损失分母只取selected，空selected显式拒绝。两主题NSP枚举使同主题后验2/3、最佳accuracy.75、最小交叉熵.477385626，明确不是BERT成绩；随机负例不等于语义不相关。四习题及双语数值、条件均核对。
- next-token-prediction：每个非空doc的BOS/内容输入与内容/EOS标签等长；BOS仅输入、EOS仅输出。文档打包同时处理边界与segment mask，不能只加EOS或删边界loss。T53.1.2支持packing事实，但不声称复刻其实现。本程序add-one bigram训练/heldout分开，独立doc定义明确；测试doc长度1/3加EOS→2/4，token平均1.457308427、doc平均1.422863486、PPL4.294385307。8个被block-mask去除的跨doc边不是8个模型错误。局部归一化不自动保证有限串总质量1；本平滑有限表EOS有正下界，终止几乎必然；即时EOS质量.142857与至多6内容词元质量.973559643保留。训练非空不排除平滑生成空串。手算单doc01的三个概率均.5、joint1/8、每目标log2/PPL2；几何终止质量7/8与独立测试一致。
- MLM：区分训练多selected同corrupted input与逐位置PLL；mask保留位置不是删token；双词片词全遮时独立头用边缘，与自回归joint重建不同。人工joint [[.45,.05],[.1,.4]]总和1；00条件9/11与.9，乘积81/110不是joint .45；expPLL总质量1.494949495，归一化00=.492567568不恢复原joint/条件。独立分布例外通过测试，不说永远不相等，也不推断masked模型不能生成。按true joint平均的PPPL piece1.514744658、word2.294451378平方关系、整词独立1.994997899，均是oracle不是BERT评价。候选基础[.1,.7,.1,.1]从01重排到00；混合log score不是概率，候选外答案不可产生。14稿中本篇所有这些解释与四答案中英一致。

## 当前验证

70项实际MDX检查通过（42算法检查+每题4结构/输出检查），程序预载自真实MDX，没有fallback。程序中英文逐字一致，与原创prototype相同；数字stdout逐项比较。十四稿schema、MDX/KaTeX、literal、文案与七份别名全部通过，实际命令和退出码在draft-commands-012i-reviewed.json。公式使用自然对数，loss最小化/max符号、条件证据、分母、代码与习题核对；六锚点、引用及主要论点完整对应。不依靠字数宣称合格，也没有把固定文案扫描称为人工创作或AI检测保证。

旧四题研究范围仍有效；新读取来源另见source-evidence-012i.md及十页visual-reading记录。原始论文缓存不入Git。没有新生产改动，故本阶段不重复全站构建和浏览器E2E。下一步七题28张真实计算SVG、候选验证后冻结出版，随后最终构建/搜索/双语页面检查。全部目标仍未完成。
