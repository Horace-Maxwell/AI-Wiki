# 011j：说话人识别、分离标注与VAD的限定研究和原型

2026-09-13。基线e1660d72ce67d61b22aeb95869c62ad2a59b13fd。三题研究与三个原创程序、48项检查完成，尚无本组MDX、元数据、SVG、候选或冻结。正式535主题/1070正文不变。

## 原始资料与实际范围

缓存`/private/tmp/aiwiki-speaker-vad-011j`。五PDF/layout文本登记source-downloads-011j.json及-xvectors；四GitHub仓库README/许可证登记github-sources-011j及-webrtc；九固定源码文件登记github-files-011j。检索/缓存不等于读完。论文图仅临时阅读，不转载为本站图。

| 来源 | 实际核读 | 拟用于正文与边界 |
|---|---|---|
| [Snyder等2018 x-vectors](https://www.danielpovey.com/files/2018_icassp_xvectors.pdf) | 作者页准确题名/链接；PDF摘要/引言、2.3统计池化和表1、2.4后端及3.1/3.2配置片段。物理第2页实际查看 | 区分说话人分类训练与注册/验证、均值/标准差、embedding位置和PLDA后端；不采用榜单、参数数目或数据量的完整复现声明 |
| [ECAPA-TDNN 2020](https://www.isca-archive.org/interspeech_2020/desplanques20_interspeech.pdf) | 摘要/引言、2.1、3.1—3.3的通道注意力统计、SE/Res2Block及多层聚合；物理第2页式1—7实际查看 | 原创pool/VJP只核给定逐通道logits，不实现产生attention的网络；第4节片段同时写MFCC与log-Mel，未解决该输入术语差异，不拼成精确前端配置 |
| [NIST SRE Chronicles](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=150476) | 第1页题名作者、任务和第2.1—2.3节cost/EER/DET；物理第1页实际查看 | 分开应用先验与测试正例比例、minDCF/EER。10/1/.01属于该文条件，不是所有年度默认；不复现历史曲线。年份2004另由[NIST元数据](https://www.nist.gov/publications/nist-speaker-recognition-evaluation-chronicles)核对，不采用网页自动“Accessed”当本项目访问日期 |
| [pyannote.audio 2.1论文2023](https://www.isca-archive.org/interspeech_2023/bredin23_interspeech.pdf) | 第1页方法/局部segmentation，第2页局部embedding和centroid clustering，第3页聚合与DER评价条件；实际查看物理第2、3页 | 区分局部speaker编号与全局身份、重叠片段避让、聚合、collar/overlap协议；不采用速度/榜单数字。论文2.1流程不等于2026代码版本 |
| [Snyder等2017 embeddings](https://www.isca-archive.org/interspeech_2017/snyder17_interspeech.pdf) | 缓存，题名/摘要开头与关键词定位；未逐段核完整方法 | 仅前史发现线索，正文若进一步引用需补读；当前技术判断主要依2018全文相关段落 |

## 固定GitHub与许可证

截点2026-09-04，全部公开仓库只读；未运行上游命令、模型或下载人声数据。

| 仓库 | 固定SHA与日期 | 阅读/许可 |
|---|---|---|
| pyannote/pyannote-audio | b749285c5cdd4636b2edc7f766f1352c8dde9369，2026-06-30 | MIT21行全文；README19—60的工具/当前社区pipeline与token条件定位；不使用其付费服务 |
| pyannote/pyannote-metrics | 349f26f3b0690513727fd626152110b3f97769f0，2026-07-29 | MIT21行及README33行全文 |
| snakers4/silero-vad | 867c2aa692646a1f1de3e94a15c9dd9f614c0acb，2026-08-24 | MIT21行全文；README1—48范围。首行badge替代文本写CC BY-NC，但链接/实际LICENSE是MIT，记录差异而非据badge推定许可 |
| wiseman/py-webrtcvad | e283ca41df3a84b0e87fb1f5cb9b21580a286b09，2021-02-15 | README1—55的接口/帧与采样率；LICENSE55行全文，wrapper为MIT、cbits/WebRTC为三条款BSD，不混成整个项目一种许可 |

定点源码实际范围：

- `metrics-diarization`：类说明及105—177行，默认collar0/保留overlap，裁剪先于Hungarian映射，hypothesis重命名及再交给identification。
- `metrics-identification`：类说明、130—173行的共同时间段、持续时间乘计数、分母及0分母返回0/1。本例分母0返回None并保留错误，明确不同。
- `metrics-matcher`：38—155标签计数及157—174共同活动Hungarian映射。参考/预测活动数与正确/混淆/漏检/误报对应；本例唯一label集、拒绝同label重叠，不声称复现重复track语义。
- `metrics-uem`：40—108的边界collar和重叠排除，确认collar是全宽、左右各一半；其它完整裁剪实现未逐行读。
- `audio-clustering`：353—401，unit normalization后centroid/median/Ward使用Euclidean、链接和阈值、大小簇分组开头；未核VBx等完整路径。本例平均余弦linkage不同于论文centroid。
- `silero-utils`：225—365参数、采样率/窗口、模型reset/输出与开头状态；404—465低阈值、最短持续、EOF、padding和秒转换；max-duration中间分支、模型wrapper和VADIterator未完整核读。字面ABOVE说明不替代代码>=；deprecated窗口参数会被512/256重写。源码低阈值默认带.01地板，和doc简写不同。
- `webrtc-vad-core`：参数定位，175—255的各频带H0/H1 GMM和近似LLR/局部判定，452—488尾部模型约束与hangover；完整模型自适应中段未读。212—218注释误写H1/H1，下一行及实际shifts_h0−shifts_h1对应H1/H0，不能照抄注释。
- `webrtc-vad-api`：82—116正输出归一成1、合法10/20/30ms长度验证；结合README的8/16/32/48kHz、16-bit mono PCM，不执行C库。
- `webrtc-vad-filterbank`：130—153能量定义、299—328低频带/高通代码及其他频带注释定位。只支持“频带统计模型不是单一能量阈值”，不宣称全滤波器位精度核验。

以上均为知识和接口参考；本组原型原创，不复制源码或图。研究文件不是新Source计数，也不计200篇论文导读。

## 数学与实际执行

preflight-011j内speaker.py130行、diarization.py108行、vad.py117行，环境Python3.12.4/NumPy1.26.4。三份完整JSON可复算。每题16项，共48项通过；包含两组中心差分、Gaussian手算与坐标变换、阈值平分/EER可达性、全局映射/UEM、重叠speaker-time、collar、零分母及VAD任意分块一致性、EOF/等号/延迟。

首个VAD命令执行因NumPy bool_无法JSON序列化失败，保全程序与真实错误在revisions/vad-json，仅转换energy_mask返回值为内置bool后输出成功。没有改变任何判定阈值、数值或测试预期；此故障发生在48项测试之前，首轮测试全部通过。

首轮48项后另探测极小正先验/成本，发现浮点归一化分母下溢，旧程序/测试/输出和真实异常保全revisions/extreme-cost。给教学参数明确下界并增加回归，48项重新通过，demo输出逐字不变；没有把数值问题掩成统计结论。

后续极小协方差探测还发现Gaussian二次型溢出，保全revisions/extreme-covariance，补教学协方差最小特征值1e−8界限与回归；正常输出保持，最终48项通过。当前测试日志tests-final-bounded.txt，先前日志只保留历史。

具体假设、推导、数值和资源界限见[DERIVATIONS](preflight-011j/DERIVATIONS.md)。下一步六篇完整双语正文：总体方法与历史分工写全，小程序明确局部范围，每篇四类解释练习；随后12计算SVG、正式候选和出版。当前无011j正文，计数保持535/1070。
