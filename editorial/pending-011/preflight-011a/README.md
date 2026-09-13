# 六程序当前证据

2026-09-12：srl14、coref15、information_extraction14、relation13、sentiment13、text_classification13，合计82项独立检查。当前报告validation-six-programs.json，完整日志tests-six-programs.txt；后四题文件及输出同目录。旧29项报告仅描述当时两个程序。IE的If A首轮失败与实体表修正单独保全。六题双语稿现有118项直接MDX检查，图和正式候选尚未完成。

---

# 011a：语义角色与共指的原创算例

Python3.12.4、NumPy1.26.4。两个程序29项独立检查通过，输出与实际输入SHA见validation.json；这是原型证据，尚无正文或正式出版。

- `srl.py`：固定谓词和候选连续区间，跳过/选取DAG、核心角色位掩码、Viterbi和对数配分、边后验、线性梯度与确定性线搜索。14项检查用独立子集枚举、Z=21/27手算、后验/参数差分、贪心冲突、可重复修饰语和非法金标。给定候选不等于自动SRL。
- `coref.py`：固定有序提及、零dummy、三项分数、先行词softmax、金标先行词集合边缘化、完整活跃参数梯度和数值拟合。15项检查用森林枚举、MAP森林/聚类反例、剪枝/None金标、下溢稳定损失、MUC/B³/CEAF及独立排列匹配。评分保留漏检/多检、按声明保留单例且零分母记0，不冒充官方CoNLL文件评分器。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-011/preflight-011a -p 'test_*.py' -v
.venv/bin/python editorial/pending-011/preflight-011a/srl.py
.venv/bin/python editorial/pending-011/preflight-011a/coref.py
```

来源范围见../source-evidence-011a.md。程序与测试为本项目原创；训练例为虚构，评分器另复核已注明来源的Pradhan2014例子，没有运行上游模型；自由参数拟合不证明自然语言泛化。还需双语讲解、真实schema/别名、图和正式路径验收。

评分算例另取Pradhan等人2014年§4的分组，正文和来源记录均注明出处；不把该算例冒充原创语料。
