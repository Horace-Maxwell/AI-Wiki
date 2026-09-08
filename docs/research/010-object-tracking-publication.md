# 目标跟踪：正式双语出版与检查

基线9f1be1defb8cc09d569e27ca0bffc639ca8bb78f；新增一个主题、两份正文、22项限定来源与七条首版历史事件。当前473主题/946正文/1046来源/285事件/396个独立Python程序，第10批23/50。论文导读仍0，整版未完成。

## 正文与计算范围

[中文](../../src/content/articles/zh/object-tracking.mdx)与[英文](../../src/content/articles/en/object-tracking.mdx)区分单目标、多目标、点及掩码跟踪；包含模板、循环核回归、SiamFC、运动预测、分配、轨迹寿命、ByteTrack、查询式跟踪和身份指标。每种语言12组展示公式、完整342行程序及实际输出、四组解释练习。

[研究记录](010-object-tracking-preparation.md)、[初始证据](../../editorial/pending-010/source-evidence-010r.json)和[补充证据](../../editorial/pending-010/source-evidence-010r-supplement.json)注明九篇原始论文、七项提交历史、三个固定仓库及出版社元数据的实际核读范围。没有把下载未读的两个代码文件、全文之外的内容或许可证开头算作全面核验。

原创程序实现矩形Hungarian、允许未匹配的门控分配、真实时间间隔的四维中心Kalman/Joseph更新、两阶段轨迹管理、原始像素模板、完整一维循环高斯核回归与单类序列指标。检测框为给定输入，没有检测器或Re-ID训练；小滤波器不是SORT七维或Deep SORT八维模型，循环核计算也不是完整图像KCF。

两个对象四帧的框全部准确，但后半身份交换，得到TP8、IDSW2、MOTA0.75、IDF1=0.5、HOTA约0.57735。低分例子丢弃第三帧后只漏输出、不切换身份，不能把它写成必然切换。循环移位2格的最佳对齐为长度8上的roll6，核响应峰值约0.902044。

HOTA论文匹配描述与固定TrackEval代码、CLEAR空帧记忆以及ByteTrack严格分数边界，均在双语中明确区分。本程序不包含基准预处理、忽略区域、多类合并或完整上游边界复现。

## 实际验证

[28项正式测试](../../tests/test_object_tracking_ml_articles.py)直接执行正式正文程序：22项数值与六项双语/输出/元数据/事件/协议/图示检查。数值独立对照包括320组矩形分配、81个门控矩阵、信息形式高斯后验、全部16种两ID四帧排列、32组FFT与稠密核回归，以及空输入、生命周期和错误案例。正式测试自包含，纳入现有CI的test_*ml_articles.py通配；冻结测试副本不是额外测试数。

新程序也以真实Python文件执行，输出与冻结stdout一致。当前实际有396个英文Python程序块；此前395个未改，新程序补入本轮检查。Python3.12.4、NumPy1.26.4，网页检查环境Node26.7.0。

Astro检查73文件，零错误/警告/提示。初次因七个历史Source的可选year被序列化为null而失败，已只将新行改为TypeScript的undefined；不改变史料日期或冻结元数据。文案和内容校验通过，最终构建946篇双语搜索索引；内部链接、片段及2974组展示公式覆盖1016个HTML页面。

Browser plugin not available；复用仓库Playwright。最终`batch-ten object tracking preserves identity association and evaluation`测试8.9秒、命令10.0秒通过：两语言HTTP200、标题、六主锚点、十二公式、实际数值、测验、clipboard stub内逐字代码复制、同主题切换、HOTA双语搜索和七事件日期。390/768/1536视口检查全页无溢出、公式/代码局部容纳、响应式图源与新增SVG文字边界；无应用控制台警告或页面异常。

实际查看中文桌面首屏、英文手机首屏、双语手机计算图、中文手机Joseph公式及修正后的英文图页脚。沿用浅色、蓝强调、无衬线、桌面目录与手机折叠布局；长公式局部横向滚动。当前4323/PID12822目录正确，中英新文章均HTTP200，没有新开用户标签或重启预览。这是新文章范围内的检查，不是全站全设备和完整无障碍验收。

## 冻结后图示修正

最终手机截图检出英文SVG页脚裁切，已缩短说明并同步桌面英文图；数值、中文图及正文不改。[纠错记录与原件](../../editorial/corrections/010r-tracking-figure/README.md)保留两SVG、生成器及修正前审校记录。重新生成时循环核响应出现约1e−17的末位变化，保护断言阻止直接更新依赖；逐字段验证1e−14以内一致后保留原data.json字节，另存再生成值。正式审校只更新两个已核对英文SVG的依赖SHA。

修正后重新完成类型/构建、链接及双语浏览器检查；浏览器测试新增getBBox文字边界断言。六份原始正文/元数据/程序/输出/测试[冻结清单](../../editorial/pending-010/object-tracking/sha256.json)保持原样，初始20项、后续22项和28项初稿验证记录也不覆盖。审校是AI作者技术检查，不是人工或独立同行评审。

## 保全与继续

[保全报告](../../editorial/pending-010/preservation-010r.json)确认3826个旧跟踪文件、472旧审校/目标、449别名、1024来源、278事件、旧关系/测验/浏览器测试都在；允许范围以外Git内容相同。137恢复原件、六新冻结文件、五图示依赖及三份纠错原件均核实。NEXT保留原文后缀，原研究、初稿和预检记录未改。

复核命令：

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_object_tracking_ml_articles.py'
npm run check
npm run lint:prose
node --import tsx scripts/validate-content.ts --report
npm run build
.venv/bin/python scripts/check-links.py
npm run test:e2e -- --grep 'batch-ten object tracking preserves'
```

生成器的浮点输出可能存在末位差异，重新运行后必须核对，不能批量刷新SHA。一次性formal-tracking-010r发布脚本已经执行，不得重跑。

上一视频/动作准确提交8dd2c477054e09835521ade1dae342ff7e4fe87e的CI34182734244已确认completed/success。本提交需推送后查询新SHA。还缺527主题、15条事件、200篇实质论文导读和配套深化/整版验收。下一组深度估计与立体视觉可共用几何研究，目前尚未核读。
