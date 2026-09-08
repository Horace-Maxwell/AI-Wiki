# 视频理解与动作识别：双语出版与验证

记录日期2026-09-07；基线36eefed16957831846a37c1f64827d25c1e34f16。本增量包含两个独立主题、四份正文、25项去重来源和11条历史事件。当前472主题/944正文/1024来源/278事件/395个独立Python示例，第10批22/50；论文导读仍0，整版未完成。

## 范围与证据

视频理解的[中文](../../src/content/articles/zh/video-understanding.mdx)与[英文](../../src/content/articles/en/video-understanding.mdx)讨论时间戳、采样、顺序、未来信息、重建捷径和长视频多模态证据。动作识别的[中文](../../src/content/articles/zh/action-recognition.mdx)与[英文](../../src/content/articles/en/action-recognition.mdx)区分片段类别、人物多标签和时间定位，解释3D算子、架构选择、共识与评测。每个主题每种语言均有八组展示公式、完整程序及实际输出、四组解释答案。

[准备记录](010-video-action-preparation.md)与[来源证据](../../editorial/pending-010/source-evidence-010q.json)保存19个文件指纹、8项arXiv提交历史与三个固定仓库版本。论文及作者代码只按所记录范围核读，没有将摘要发现或许可证开头等同全文阅读。视频14项、动作13项引用共享Two-Stream和AVA，生产来源合入25个唯一ID；事件也按唯一ID合入，不因跨主题关联重复计数。未执行上游代码或再分发第三方视频、权重、图片。

视频程序对真实时间戳序列作最近采样：选0、0.20、0.40秒会漏掉仅在0.08秒的事件。完整72参数单头分离时空注意力核实现前后向；没有位置时反转帧后的池化差为浮点误差，有固定时间位置时差约0.00081004。因果遮罩测试检查未来扰动；管状遮罩展示重建捷径，并用摄像机/世界运动的代数反例说明图像证据的歧义。联合与分离注意力计数为2,458,624和319,872，指分数元素，不是运行时间或完整FLOPs。

该小核没有原TimeSformer的多头、类别token、LayerNorm、MLP和temporal_fc等完整结构。合成目标损失2.1837587307→2.1636389033不是视频分类成绩。给定时间位置能提供顺序信息，也不证明训练后的时间理解能力。

动作程序实现从原始合成像素到预测的完整24参数3D分类器、全部梯度与一次更新。左右移动的点具有相同平均图像；训练损失0.7000520421→0.6988404730，预测仍为[0,0]而真值[1,0]，正文与图保留这个错误。2D权重按时间重复并除以长度的静态等价性仅在相应有效边界成立，补零首窗可只有2/3响应。

平均logit再softmax与先softmax再平均会分别给类别0约0.6608与0.3453的概率，改变答案。时间评测实现连续区间IoU与单类跨视频包络AP；TP/FP/TP得到5/6，重复检测不能再次认领同一真值。程序没有完整ActivityNet协议、多类/忽略项或AVA空间框评测，不冒充真实基准复现。

## 检查与界面

[正式测试](../../tests/test_video_action_ml_articles.py)共36项：27项数值、7项双语/输出/元数据/共享契约和2项图示绑定。72个注意力参数及18个输入、24个分类器参数及60个输入均有中心差分；因果隔离、管状掩码、3D标量对照/伴随、共识、多标签BCE、AP短序列穷举及边界输入有独立检查。最近一次正式运行36项通过，耗时0.091秒。预检27项和初稿34项与正式测试重叠，不能相加为额外测试。

四份MDX编译与共32组展示公式KaTeX渲染通过。初稿去套话时一次数字空格处理误改c3d/i3d引用别名，双语引用检查检出失败；冻结前已恢复并重新通过34项初稿检查。历史validation.json与draft-validation.json保持原检查范围及SHA，不更新为加入图示后的内容。

[图示生成器](../../scripts/render-video-action-examples.py)调用正式程序的实际结果，生成8个原创SVG和2个data.json。两主题的[视频冻结清单](../../editorial/pending-010/video-understanding/sha256.json)与[动作冻结清单](../../editorial/pending-010/action-recognition/sha256.json)各记录六个原稿/元数据/程序/输出/测试文件，10个图示依赖绑定正式审校。没有冻结后正文修正。审校属于AI作者技术自查，不是人工专家或独立同行评审。

Astro检查73文件，零错误、警告及提示；文案和内容校验通过。最终静态构建完成，944篇进入双语Pagefind索引；静态链接、片段与2950组展示公式检查覆盖1014个HTML页面。

Browser plugin not available，复用仓库Playwright。最终两组浏览器测试各7.5秒，命令共11.6秒通过：两语言HTTP200、标题、六主锚点、八公式、实际数值、正确测验、clipboard stub中的完整代码、同主题切换、TimeSformer/SlowFast搜索，以及11项事件。390/768/1536宽度检查响应式图源、整页无溢出与公式/代码局部容纳；没有应用警告、页面异常或错误覆盖层。

实际查看两篇的中英手机计算图、中文桌面计算图、中文手机公式，另查看视频中文桌面首屏和动作英文手机首屏。图中的选帧、遮挡颜色、损失、错误预测和AP与程序一致。手机长公式局部滚动；页面延续浅色、蓝强调、无衬线及目录布局。截图由浏览器测试生成于`/tmp/aiwiki-010q-*`，不是全站所有设备或完整无障碍验收。现有4323/PID12822工作目录及两篇新页HTTP200已确认；没有重启进程或新增用户标签。

复核入口：

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_video_action_ml_articles.py'
.venv/bin/python scripts/render-video-action-examples.py
npm run check
npm run lint:prose
node --import tsx scripts/validate-content.ts --report
npm run build
.venv/bin/python scripts/check-links.py
npm run test:e2e -- --grep 'batch-ten (video-understanding|action-recognition) preserves'
```

渲染脚本只用于检查一致性；输出若变化，须查原因及受影响审校，不能刷新SHA掩盖差异。一次性fill/formal/publish脚本已经执行，不得重跑覆盖冻结材料。

## 保全与下一步

[保全报告](../../editorial/pending-010/preservation-010q.json)核实3774个旧跟踪文件仍在；允许改动以外Git内容相同。470旧审校/目标、447别名、999来源、267事件与旧先修/关系/测验保持；137恢复原件、12新冻结文件和10图示依赖SHA通过。NEXT保留原文本作为后缀。此前未冻结的四份双语初稿仅加入计算图，原版本仍在基线Git历史。

元指导已包含21文件，本轮复核101个本地链接、命令、目标及4项校验器回归通过。原规范沿用，不另建平行标准。上一图像检索准确提交987d10d0ce5851363133355086376e63a5b05ac3的CI34180451101已确认completed/success；本提交CI须推送后按新SHA独立查询。

剩余528主题、22条事件、200篇实质论文导读，以及配套深化和整版验收。下一主题object-tracking，来源核读尚未开始。
