# 011j：说话人与VAD六篇双语稿

2026-09-13，基线1c0d03105a1ab8db2522202ddd24ed907e3a2886。speaker-recognition、speaker-diarization、voice-activity-detection各有完整中英文MDX及元数据，22组显示公式、12组解释练习、3个原样程序和11项限定来源。只写入drafts-011j，没有候选/冻结/出版，正式535主题/1070篇不变。

研究范围沿用[source-evidence-011j](source-evidence-011j.md)和[DERIVATIONS](preflight-011j/DERIVATIONS.md)，没有重抓原文或扩大已读声明。2017 speaker论文仅线索，不放入正文引用；实际使用2018 x-vector、ECAPA、NIST2004、pyannote2023与固定metrics/WebRTC/Silero范围。

## 实际检查

`check-speaker-vad-drafts.py`从英文MDX执行完整程序，核对中文/原型代码逐字相同；每题16原型检查、4结构/对应/复算检查和2正文手算，共66项，最终全过且无跳过。speaker有8显示公式、diarization6、VAD8。真实生产schema表达式、MDX/KaTeX、literal AST、别名和现行文案扫描对6篇通过。当前每题报告validation-final/checks-final，schema/prose/mdx/literal/aliases均为011j-final。图与实际页面尚待检查。

首轮仅speaker失败：正文链接roc-auc还只有目录，没有正式文章。将该链接改到现有model-evaluation并调整两种语言；三题元数据的roc-auc/confusion-matrix先修也改为已出版model-evaluation。原两篇speaker正文、三元数据和初轮报告/日志保留draft-revisions-011j/prerequisite-links。没有改公式、程序、来源、数值或练习，修改后重新执行66项及各语法检查，没有创建假页面填洞。

`.body`保留初始写作输入，不是最终稿；后续以当前`.mdx`为准，禁止从旧body恢复未修链接。规范风格依docs/STYLE及已固定Humanizer参考，手工AI作者逐段编辑，不保证检测结果，也不声称人工写作。

## 逐题内容质量检查

检查者为同一AI作者，不是独立或人工同行评审；最终SHA在checkpoint中绑定。

| 维度 | speaker-recognition | speaker-diarization | voice-activity-detection |
|---|---|---|---|
| 独立覆盖 | 辨认/验证、开闭集、文本相关性、i/x-vector/ECAPA路线、注册/评分/阈值分工 | 谁在何时说话，匿名标签与音轨分离分开；局部活动到全局聚类/聚合及计分 | 语音存在性而非能量/词句/身份；声学特征、统计/神经检测、状态和区间分开 |
| 专业性 | theory逐式核训练CE、通道池化及两路VJP、单位平均、EER插值/DCF先验及供给B/W Gaussian | theory核平均联结、全局一对一映射、错误分解、speaker-time、先裁剪再映射及全宽collar | theory核实际末帧能量/过零、dB增益、一般混合LLR、迟滞/持续时间、结束与决定时刻、补边和分母 |
| 可理解性 | 三人档案问题开场；均值方向手算与已命名变量，再引入矩阵生成模型 | 两人打断开场；从匿名改名到瞬时人数，再乘时长，完整六秒例子可手数 | 轻声指令/响机器反例；每层输入输出明确，逐帧跟踪第6低帧到第8读完 |
| 有趣与用途 | 同分EER.5却无单一阈值；EER.25与成本阈值.9不同；开集拒绝 | 同一预测在三协议下DER不同；名字改变不变分；重叠分母不是录音长度 | 同能量不同标签反例；阈值等号、短低帧中断和EOF尾；所有分块点一致 |
| 实现 | 130行原样，Python3.12/NumPy1.26.4；给定attention/embedding/scores/covariance，不冒充声学训练 | 108行，K<=6穷举与平均联结，零分母None及唯一label轨道约束明确不同于库 | 117行，能量基线与供给概率状态机；与Silero重置、strict长度、padding及32ms窗口不同 |
| 练习 | 理解闭集强选、注册方向手算、同分边界、成本改变的阈值迁移；4解释答案 | 全局改名、重叠手算、collar边界、空参考报告；4解释答案 | 能量信息不足、等号、40ms等待手算、EOF/分块迁移；4解释答案 |
| 双语表达 | 逐段比较训练类别/未来注册、稳定项、链式缺口、先验与插值条件；8公式和程序一致 | 逐段比较label/track、UEM/完整宽度、协议、复杂度和空分母；6公式和程序一致 | 逐段比较统计/神经、状态/时间、末帧和具体库差异；8公式和程序一致 |
| 证据与阅读 | 3有效来源及已出版model-evaluation链接；英文引用前留空格 | 5限定来源，层次聚类链接存在；6锚点/自然解释；真实页面未验 | 3限定来源，audio-signals链接存在；无隐式JSX花括号，真实页面未验 |

原型的48项与最终稿的66项是不同执行范围，不合并冒充新增主题或模型基准。下一步12张真实计算SVG、独立图/插文验证、正式候选/冻结与整组页面验收。200篇实质论文导读仍另待编写。
