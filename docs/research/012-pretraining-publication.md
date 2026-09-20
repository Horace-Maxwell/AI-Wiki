# 预训练、模型与词元目标：七题出版验收

2026-09-20。新增encoder-decoder-llm、bert、gpt、t5、pretraining-objectives、next-token-prediction、masked-language-modeling七题十四篇。累计596主题/1192正文、1412来源、519Python+1Prolog，第12批46/50。本组42公式对、28组解释习题、8去重引用（4新增、4精确复用）及28原创计算SVG。单AI作者限定来源核读与技术检查，不是独立人类专家审校。

42原创原型检查随后在70实际MDX检查中重新执行，不叠加计数。15数值/几何与85图文联合检查通过，42独立浏览器组合及14张最终独立图实际查看。99正式候选检查与七项命令通过后，冻结42payload；69个候选文件合入。T5词元序列、实际拟合误差、NSP抽样歧义、不同条件熵、EOS与分母、PLL非归一反例都保持可计算边界，没有冒称预训练模型复现。

第一轮图检查发现两个英文手机标题在后备字体越界，保存原件后缩短标题；第二轮42组合通过。第一轮候选第七步发现每题只有一个学习目标，保存旧settings/metadata后追加为三个具体双语目标；只变学习目标。新70元数据/MDX与99候选通过。图检查点因完整settings哈希改变而拒绝，后经严格证明唯一变化是objectives追加、topic keys/所有资产与代码完全一致，重跑15数值检查并明确复用42浏览器结果及14实看截图。没有仅刷新哈希制造通过。

最终页面实看又发现BERT英文intuition小标题错误暗示“词元可见但标签仍隐藏”，与正确中文及随后双语解释不对应。改成“A prediction target need not be masked”，只改英文h2文本；冻结稿及SHA保持不变，正式测试验证精确单次替换和其他字节保全。[纠错记录](../../editorial/corrections/012i-bert-selection-heading/review.md)保留旧文件/截图与新验收。不得重跑旧出版生成器恢复旧标题。

纠错后的最终155类型文件及2KaTeX守卫、4437算法回归、文案/内容、静态构建通过，索引1192篇；内部链接与4814显示公式覆盖1262HTML。60Vitest在本轮首次执行通过，标题纠错未改变应用运行时代码及其测试，明确复用该结果。最初E2E数组拼接错误导致类型检查失败，原文件和types.txt保留；随后正确版本及标题纠错后版本分别通过。

最终7双语E2E通过（1.3分钟），包括准确页面标题、BERT修正后的双语小标题、来源/公式、先修跳转、键盘锚点、测验、同题带锚点语言切换、别名及正文搜索、复制回调，以及390/768/1536宽度和四种后备字体边界。使用已安装Chrome/Playwright，Browser插件不可用；静态4325独占服务。复制回调使用桩，不冒称系统剪贴板；未改收藏/进度与经典补充，没有宣称本轮重跑。

实际看21张最终文章图（每题英文桌面首屏、中文手机首屏、中文手机嵌图）。原预览4323/PID21614的cwd及目录、旧LeCun与七新题共九条HTTP200已核，不新开用户标签。旧11079文件、137恢复payload及旧来源/关系等保全；八个目标元数据变更和BERT标题纠错有精确例外验证。

[研究范围](../../editorial/pending-012/source-evidence-012i.md)、[正文审读](../../editorial/pending-012/source-evidence-012i-drafts.md)、[图文候选](../../editorial/pending-012/source-evidence-012i-integrated.md)、[质量记录](../../editorial/pending-012/quality-review-012i.json)、[最终证据](../../editorial/pending-012/publication-validation-012i.json)、[保全](../../editorial/pending-012/preservation-012i-publication.json)。

剩余404主题/808正文、200实质论文导读及配套深化和整版验收。下一组四题仅定位并缓存五论文及两个固定版本GitHub项目，见[012j入口](../../editorial/pending-012/intake-012j.md)，尚未核读新方法或写稿。私有工作分支备份；准确远端提交/CI另核，不把无CI运行称为成功。
