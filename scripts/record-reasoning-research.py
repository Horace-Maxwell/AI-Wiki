"""Bind actual013f source reading and six independently checked finite programs."""
from pathlib import Path
import hashlib,json,platform
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';CACHE=Path('/private/tmp/aiwiki-reasoning-013f')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 pages=sorted(CACHE.glob('*-p*.png'));assert len(pages)==14
 text='''# 013f 推理与验证六题：限定研究

2026-09-20，单AI作者，不是独立人工评审。生产基线4a129048514815070614f259ab5204bcc8971e15，624主题/1248正文。六原论文固定PDF及文本SHA见pdf-downloads-013f.json；14张选定方法页全部实际查看。抽取文字单独限定，不声称阅读全文。

| 论文 | 实际核读位置与关键限定 |
|---|---|
| Wei CoT v1 | PDF2第2/3.1节，另读同处文字。中间步骤、少样本问题-推理-答案示范、八示例与顺序种子；作者明确内部计算完整解释仍是开放问题。v1为七作者，标题无连字符，不挪用后期摘要的模型/基准数字 |
| Wang self-consistency v1 | PDF2/3第2节及文字。路径采样后按解析答案取众数，二元才等于过半票；平票取首次遇到的答案；与条件概率加权区分。本文精确计数中的均分平票是对iid随机排列下首次遇到规则取期望，不偷换固定序列规则 |
| Yao ToT v1 | PDF3/4第3节及文字。思考单元、sample/propose、value/vote、限宽BFS与DFS回溯；评分是启发式。程序使用精确算术规则代替LM生成和评估，不称原LM实验复现 |
| Snell test-time v1 | PDF5/6/7第3.1/3.2、4、5.1/5.2及相应文字。按题分配预算、真实与模型预测难度、2048样本难度估计；论文实验未计该估计开销，两折选择；rollout目标是采样策略下reward-to-go，不等同局部步骤语义正确。该配方最后一步评分、再按最终答案加权汇总；不将乘积写成所有PRM通用标准 |
| Lightman process v1 | 第2/2.1文字，PDF4/5/6第2.3—2.6实看。固定生成器、不做生成器RL；正/负/中性步骤标签、首错后停止监督、ORM最终答案可能假阳性、该PRM配方用步骤概率乘积。大规模ORM/PRM训练集不可完全公平直比；不把best-of-N结果称RL训练效果 |
| DeepSeek-R1 v1 | PDF5/6/11第2.1、2.2.1—2.2.3、2.3.4实看。R1-Zero与冷启动R1不同；GRPO组归一化、准确性/格式规则奖励；完整R1通用数据还用偏好奖励。不能将R1-Zero的无神经奖励说法推广到完整R1，也不能将作者基准当本项目复现 |

三个固定GitHub项目见github-sources-013f.json。实际读各README前26行、LICENSE前7行：ToT官方仓库、OpenAI PRM800K、DeepSeek-R1均见MIT许可标题。ToT读取到项目说明；PRM800K读取数据/标注结构入口；DeepSeek此次只读到横幅链接，未查看训练器或权重许可详情。没有执行/复制上游脚本或数据，代码MIT不能替代其他权重/数据条件。此前缓存cutoff参数误传时间戳被格式守卫拒绝，未写报告；改为日期2026-09-04后缓存成功。

六个原创程序：有限链联合/边缘分布；精确多项众数与共同冲击相关采样；有理数限宽搜索；预算动态规划和修订马尔可夫链；带首错掩码的过程/结果逻辑模型；受限AST牌面验证器与策略梯度。无真人标签、语言模型调用或GPU训练。

42独立原型检查中初次1失败：过程模型未拒绝NaN正则强度。保留初始日志、修前程序及stdout，补有限性校验；实际stdout逐字节不变，全部42重验通过。梯度有限差分、独立全排列投票、动态规划对照穷举、精确分数搜索与牌守恒、验证器拒绝表达式调用、零方差组优势和正常数值边界均实际执行。

特别保留局限：CoT的小表不是语言推理模型；自一致性相关冲击是原创分布；ToT启发式不是LM；预算最优依赖已知概率和理想验证器，难度探测另扣成本；过程模型使用算术残差这一oracle特征，只演示监督/校准而不声称学会算术；可验证奖励只做有限策略梯度，不是PPO/GRPO训练，有限步残差如实报告。六题待正文、图与正式出版，不增加生产计数。
'''
 out=P/'source-evidence-013f.md';assert not out.exists();out.write_text(text)
 log=P/'prototype-tests-013f-reviewed.txt';assert 'Ran 42 tests' in log.read_text() and '\nOK\n' in log.read_text()
 files=[*sorted((P/'preflight-013f').glob('*.py')),*sorted((P/'preflight-013f').glob('*.json')),log,P/'prototype-tests-013f-initial.txt',out,Path(__file__),P/'settings-013f.json']
 files.extend(p for p in (P/'preflight-revisions-013f').rglob('*') if p.is_file())
 record=dict(status='passed',date='2026-09-20',reviewer='Single AI author',prototypeTests=42,initialFailures=1,environment=dict(python=platform.python_version(),numpy=np.__version__),scope='Fourteen selected method page images actually viewed; scoped extracted text separately read. Six finite prototypes; no publication, real human feedback or language-model experiment.',viewedPages=[dict(path=str(p),sha256=sha(p)) for p in pages],files={str(p.relative_to(R)):sha(p) for p in files})
 with (P/'prototype-validation-013f.json').open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
 print('Six prototypes42 checks and14 scoped source pages recorded; production unchanged.')
if __name__=='__main__':main()
