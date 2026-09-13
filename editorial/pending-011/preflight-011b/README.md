# 011b 原创程序

`topic_models.py`实现普通稠密pLSA EM、固定phi的新文档fold-in与明确分母的预测评测；不实现原论文TEM。`lda.py`实现积分后的Gibbs更新、缓存主题总数、保存样本与逐状态预测平均，并以受限穷举提供参照。

Python3.12.4、NumPy1.26.4；33项独立原型检查见`tests-first.txt`。当前程序随后完整嵌入双语MDX，45项正文检查直接执行MDX；当前SHA与对应报告见上层`checkpoint-011b-drafts.json`。两个initial.stdout文件仅保留早期烟雾输出；当前stdout对应最终程序，其中pLSA增加了对数困惑度和溢出/空目标状态。

没有把原型运行成功当成出版、研究语料复现或人类可解释性评测。下一步生成真实计算图，验证后才进入正式候选及冻结阶段。
