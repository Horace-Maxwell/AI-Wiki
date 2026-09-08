# 010ab：词向量三个原创计算原型

2026-09-08。Word2vec、GloVe、fastText的完整可运行程序已完成，全部60项检查通过，每题20项。依赖Python3.12.4、NumPy1.26.4；最终输出在各*.stdout.json，代码/测试/输出SHA与环境在validation.json。结果先由同版本本机Python产生，随后在仓库.venv逐字节重现。全部只是原型，不计为新正文或正式审校。

| 程序 | 能核对的教学问题 | 明确的实现边界 |
|---|---|---|
| word2vec.py | 固定窗口SG/CBOW事件、双参数表、全softmax与SGNS目标、平均上下文严格链式梯度、重复噪声累积、0.75噪声分布、固定样本目标下降 | 主SGNS默认允许噪声抽到正目标；这与作者C的跳过/别的重抽政策不同。按事件平均，不混同比按中心词归一化。没有层次softmax、动态窗口、子采样或语义评测 |
| glove.py | 句界内距离倒数共现、对称/单向选择、正计数上的半缩放加权平方目标、两套偏置、梯度及全批次回溯下降 | 教学xmax=3而非论文100；没有用log(1+x)替代目标。没有复刻作者自适应/异步优化器。跨表分数可在可逆变换下不变，词向量余弦却改变，不把目标拟合等同唯一语义几何 |
| fasttext.py | 码点字符n-gram、全词独立行、signed-byte兼容哈希、重复桶累积、sum/mean严格梯度、固定平方根负样本、已知/OOV特征轨迹 | 主训练sum、导出mean，各自声明；不声称固定库无监督梯度等价。参与更新的桶不等于见过该原始子串，更不等于语义正确。无特征OOV明确零向量；未更新随机桶仍可贡献非零值 |

实际例子：Word2vec的七句原创语料产生28个SG事件或21个CBOW事件，三个不同目标均单独下降；不能跨目标数值比优劣。GloVe本例半平方和从5.584310降至0.002498，只说明拟合给定共现目标。fastText十二词元/六句的固定目标从2.082240降至1.211318，未测泛化。

fastText的catlike有13个特征出现，其中6项桶曾参与更新，但只有3项原始n-gram在词表字串集合见过；東京的3项特征中2项桶参与过更新，却没有原始n-gram见过。桶数1时，zzzz与qqqq没有共同原始子串仍得到相同向量。é的UTF-8 legacy signed哈希为1023043777，unsigned FNV-1a为513665217，ASCII a则都为3826002220。不要把不同哈希约定随意替换。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010ab -p 'test_*.py' -v
.venv/bin/python editorial/pending-010/preflight-010ab/word2vec.py
.venv/bin/python editorial/pending-010/preflight-010ab/glove.py
.venv/bin/python editorial/pending-010/preflight-010ab/fasttext.py
```

原型使用完整精度与固定种子；测试采用独立手算和中心差分，梯度容差2e-9绝对/2e-6相对。没有通过放宽断言来隐藏失败。源文定位和实现差异见../source-evidence-010ab.md，原论文/作者代码只作限定阅读，不在这里分发或运行。

下一步写三题完整双语MDX，包含四组解释习题，直接从最终MDX重跑程序，再制作图和正式检查。现有生产仍492/984，严禁将原型输出或本README计为正文、论文导读或完整复现。
