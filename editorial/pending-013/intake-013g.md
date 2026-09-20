# 013g：上下文学习、提示设计、少样本与结构化输出

接续in-context-learning、prompt-engineering、few-shot-prompting、structured-output。六篇固定PDF、三份规范网页和三个作者项目README已缓存，报告为pdf-downloads-013g.json、page-downloads-013g.json、github-sources-013g.json。当前仅发现、摘要定位和缓存，尚未核读方法或写稿，不增加630/1260。

发现入口均为原论文arXiv版本页：Garg等2208.01066v1、Reynolds与McDonell2102.07350v1、Min等2202.12837v1、Geng等2501.10868v1、Zhao等2102.09690v1。GPT-3使用已有brown-gpt3-2020-v4，需补本次实际locator并保留原Source对象。RFC8259也已有rfc8259-json，缓存.html地址只是原文获取位置，不能据此重复登记。JSON Schema选择固定2020-12 validation与core，不把网站现时推荐当截点史实。

独立范围：ICL解释参数不更新时的条件适应及可能机制，不断言只有一种解释；提示工程讲明确任务、输入边界、输出合同与分离验证集的迭代；少样本讲示例内容、次序、标签与覆盖，不重复ICL总论；结构化输出讲语法、schema、语义与业务验证分层及失败处理，区别于已出版的约束解码算法。Min的特定分类实验不能概括成正确标签一概无用；Garg的训练过的函数任务不能冒充通用LLM机制证明。JSON有效不等于事实正确或业务可用。

计划共享源核读后完成四个原创有限程序和双语正文，验证假设、反例与边界。若只用线性估计、表格概率或手写解析规则，须明示不是实际语言模型测试。每篇至少两实际核读来源，数字只用固定版与实际页支持。

GitHub按2026-09-04截点固定：dtsip/in-context-learning@338337192195827c58356f9b627e5f999ea703d2；Alrope123/rethinking-demonstrations@d8267faf528be6d53e83beb298e98964405d02c2；epfl-dlab/JSONSchemaBench@8003e8405c4d8d8b327b1eb472c9856297d75493。后两根目录未检出许可文件，不能据此认定无许可或默认允许复制。下一步读README/许可范围，不执行上游代码。

缓存/private/tmp/aiwiki-prompting-013g；丢失后按仓库内清单重取。研究、正文、原型、图、冻结与出版状态分开。先保全013f提交，禁止重跑013f出版生成器覆盖冻结数据。
