# 013h 可靠性与迁移：研究和原型记录

单AI作者检查；事实截点2026-09-04，实际读取2026-09-20（缓存UTC跨至09-21）。原论文下载/文字提取SHA见pdf-downloads-013h.json；下载不等于阅读。固定版本输入见research-inputs-013h，原始PDF和仓库README不纳入本站再分发。

## 实际读取范围

共实际查看25张PDF页图，其中24张方法/实验/局限页、1张参考文献页。method-pages.json保留最初选择：TruthfulQA PDF12实际为参考文献，不能作为第3.2节证据；随后直接按PDF页码读取并查看PDF6。additional-pages.json记录此定位修正和Brown PDF33；另已查看Hinton PDF3，补记于此。不要用pdftotext换页字符的切片序号冒充PDF物理页码。

| 主题 | 固定版本、物理页码 | 采用的论点、借鉴点与未覆盖范围 |
|---|---|---|
| 幻觉 | TruthfulQA v1 PDF4/6；SelfCheckGPT v1 PDF3/4 | 事实真实性与信息量分开；拒答不等于提供有用信息；采样一致性是检测信号，不能证明真值。SelfCheck首版只按所读BERTScore/MQAG方法讨论，不混用README后来加入的NLI和LLM提示变体。65段526句是首版研究范围，不是后续数据版本。 |
| 校准 | Kadavath v1 PDF10/11/13/14；Tian v1 PDF2/3 | P(True)评价具体候选答案，P(IK)估计能否答题；语言置信度、答案事件与token概率不等价。Tian首版ECE采用分箱平方误差，本稿原创实验明确另用L1 ECE。不能把特定RLHF实验温度2.5当通用设置。 |
| 蒸馏 | Hinton v1 PDF2/3；Gu v1 PDF3/4 | 温度软目标及T²缩放、前向/反向KL、学生容量和采样分布。Gu首版题名为Knowledge Distillation of Large Language Models；其长度归一化印刷分母T-t-1有端点疑问，不复制该公式，不声称复现MiniLLM。 |
| 合并 | Model soups v1 PDF3；Task Arithmetic v1 PDF2；TIES v1 PDF5 | 共用初始化、验证集筛选、相对基座的任务差分。TIES按更新和选符号，非人数多数票，同向非零值才进入均值。自行明确top-k平局与零符号约定；未运行任何真实checkpoint。TIES首版题名为Resolving Interference When Merging Models。 |
| 推理评测 | GSM8K v1 PDF3；GSM-Symbolic v1 PDF5/10；HELM v1 PDF5/29/31 | 保持答案/改变答案的有效变体、模板依赖、局部鲁棒性、多个指标。GSM8K首版7.5K/1K是论文取整报告，不替代当前数据精确计数；GSM-Symbolic结论限所测模型/预算。原创瓷片题不复用基准数据。 |
| 局限 | Brown v4 PDF33；HELM v1 PDF5/29/31 | 历史GPT3局限及污染评估限制不能普遍化为所有模型定理；场景与指标覆盖须明确缺口。八世界信息上限由本稿独立推导，不归因给两篇论文。 |

上述论文方法页已直接查看。来源身份的标题/作者读取缓存首页文字；HELM首页前16行另读。未读取的正文、附录、完整实验均不声称已核验。Hinton与Brown使用现有Source原对象，新增locator在此记录，不改变其历史访问说明。

## GitHub发现与许可范围

版本、文件路径、哈希见github-sources-013h.json。六仓库均只读README前20行和LICENSE前9行；这不是完整源码或完整许可审查。

- sylinrl/TruthfulQA：Apache-2.0开头；README开头主要是元信息及基准canary，不复制canary或题库。
- potsawee/selfcheckgpt：MIT开头；README方法清单含后续变体，不能倒灌首版论文。
- microsoft/LMOps：根目录MIT开头；README是总体项目介绍，未审MiniLLM子目录实现或其材料许可。
- prateeky2806/ties-merging：BSD-3-Clause开头、Salesforce版权；仅阅读作者/安装简介。
- apple/ml-gsm-symbolic：Apple自定义许可开头；未核全文、不再分发数据；README的数据格式与解析器提示仅作发现线索。
- stanford-crfm/helm：Apache-2.0开头；README前20行主要为徽章，不冒充方法阅读。

没有执行上游脚本、下载模型权重或复制数据。六程序均为原创有限教学实验；不声称复现论文的模型成绩。

## 原型检查与修订

preflight-013h包含六程序、六stdout及独立test_reliability.py。42项测试实际通过，日志tests-initial.log；包括独立手算、梯度有限差分、全部小算术组合、枚举决策规则上限与非法输入。

首次运行前审读发现两处问题，原代码保留在preflight-revisions-013h/before-api-and-variant-fix：
1. 温度变换可把浮点概率舍入为1，指标接口需允许闭区间端点，并用按标签选取对数损失避免0乘无穷。拟合和logit输入仍要求开区间。正确确定预测NLL=0，错误确定预测NLL=无穷。
2. 加法变体原来4+3换成5+2，答案仍为7，不适合展示答案变化。改为5+3，减法与乘法同样改变答案。这是运行前修订，不记为失败测试。

42项通过只证明当前原型的检查范围，不代表正文、图、正式出版或独立人工审校完成。
