"""Create the explicit first 013 batch contract; preserve existing source objects."""
from pathlib import Path
import json,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def bi(en,zh):return dict(en=en,zh=zh)
def main():
 existing=json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True));sources={s['id']:s for s in existing}
 rows=[
 ('training-doremi-neurips2023','DoReMi: Optimizing Data Mixtures Speeds Up Language Model Pretraining','Sang Michael Xie; Hieu Pham; Xuanyi Dong; Nan Du; Hanxiao Liu; Yifeng Lu; Percy Liang; Quoc V. Le; Tengyu Ma; Adams Wei Yu','https://proceedings.neurips.cc/paper_files/paper/2023/file/dcba6be91359358c2355cd920da3fcbd-Paper-Conference.pdf',2023,'Read section 2, equation 1 and Algorithm 1; visually checked PDF pages 3–4. Reference/proxy/main separation, per-token clipping before domain aggregation, exponentiated updates and averaged weights. No benchmark or large-model transfer reproduced.','读第2节、式1与算法1，实看PDF3/4；参考/代理/主模型分工、先逐词元截断再按域汇总、指数更新与平均权重，未复现基准或大模型迁移。'),
 ('training-dedup-acl2022','Deduplicating Training Data Makes Language Models Better','Katherine Lee; Daphne Ippolito; Andrew Nystrom; Chiyuan Zhang; Douglas Eck; Chris Callison-Burch; Nicholas Carlini','https://aclanthology.org/2022.acl-long.577.pdf',2022,'Read sections 4–4.2 and beginning of 5; visually checked PDF3–5. Exact substrings versus near-duplicate documents, suffix arrays, MinHash candidates plus edit-similarity filter, connected components and validation/test priority. No corpus-scale benchmark reproduced.','读第4至4.2节及第5节开头，实看PDF3—5；精确子串/近重复文档、后缀数组、MinHash候选加编辑相似度过滤、连通分量与验证/测试优先，未复现大语料基准。'),
 ('training-dedup-privacy-icml2022','Deduplicating Training Data Mitigates Privacy Risks in Language Models','Nikhil Kandpal; Eric Wallace; Colin Raffel','https://proceedings.mlr.press/v162/kandpal22a/kandpal22a.pdf',2022,'Visually checked PDF3 and6: duplicate definition, sequence versus document duplication and section5 comparison of two 1.5B C4 models; read section6 text on broader duplication. Reported mitigations are not a formal privacy guarantee or our replication.','实看PDF3/6：重复定义、序列/文档层区别与第5节两个1.5B C4模型比较；另读第6节更广重复定义，作者缓解结果不是形式化隐私保证或本项目复现。')]
 for id,title,authors,url,year,en,zh in rows:
  assert id not in sources;sources[id]=dict(id=id,title=title,authors=authors,url=url,year=year,kind='paper',accessed='2026-09-20',note=bi(en,zh))
 specs=[
 ('compute-optimal-training','compute_budget','ComputeBudget',7,'concept','advanced',
  bi('Compute-optimal training: spend the budget on size or tokens?','计算最优训练：预算花在参数还是词元上？'),
  bi('Derive a constrained model/data allocation, then test memory caps, data caps and a separate inference budget.','推导模型与数据的预算分配，再检验内存上限、数据上限和额外推理开销。'),
  ['scaling-laws','derivatives'],['data-mixtures','model-evaluation'],['compute optimal training','Chinchilla allocation','计算最优分配'],
  [bi('Derive the optimal allocation under a stated dense-training cost model.','在明确的稠密训练成本模型下推导最优分配。'),bi('Check boundary optima when model or data size is capped.','验证模型或数据受限时的边界最优解。'),bi('Explain why counting inference demand changes the optimization problem.','解释计入推理需求为何改变优化问题。')],
  ['scaling-hoffmann-2022-v1','scaling-kaplan-2020-v1'],
  bi('At fixed training budget, why can a larger model have higher loss?','训练预算固定时，更大的模型为何可能损失更高？'),
  [bi('It may receive fewer training tokens under the same cost constraint.','在同一成本约束下，它可能见到更少训练词元。'),bi('The loss floor must increase with every parameter.','每增加一个参数，损失下限必然上升。'),bi('Parameter count never affects loss.','参数量从不影响损失。')],
  bi('The budget couples model size and training amount; the optimum balances both residual terms.','预算把规模与训练量联系起来；最优解平衡两项剩余损失。')),
 ('data-mixtures','data_mixtures','DataMixtures',7,'concept','advanced',
  bi('Data mixtures: which examples get the next update?','数据混合：下一次更新该看哪些例子？'),
  bi('Separate document and token shares, train a two-domain model, and compare raw-loss and reference-adjusted reweighting.','区分文档与词元份额，训练双域模型，对比按原始损失与参考差值重加权。'),
  ['cross-entropy','gradient-descent'],['compute-optimal-training','data-deduplication'],['pretraining data mixture','domain reweighting','DoReMi','域重加权'],
  [bi('Convert domain sampling weights into expected token exposure under variable lengths.','在长度不同时，把按域抽样权重换算为预期词元暴露。'),bi('Derive the weighted Bernoulli optimum and inspect per-domain trade-offs.','推导加权伯努利最优解，检查各域取舍。'),bi('Distinguish mean excess loss from clipping each token before aggregation.','区分平均超额损失与逐词元截断后汇总。')],
  ['training-doremi-neurips2023','pretraining-gpt3-neurips2020'],
  bi('Two domains are sampled equally by document, with mean lengths 1 and 8. What are their expected token shares?','两个域按文档各抽一半，平均长度为1和8，预期词元份额是多少？'),
  [bi('1/9 and 8/9.','1/9与8/9。'),bi('1/2 and 1/2.','1/2与1/2。'),bi('8/9 and 1/9.','8/9与1/9。')],
  bi('Expected token mass is proportional to domain probability times mean document length.','预期词元量正比于域抽样概率乘以平均文档长度。')),
 ('data-deduplication','data_dedup','DataDedup',7,'engineering','intermediate',
  bi('Training-data deduplication: a match is a decision, not just a hash','训练数据去重：匹配之后，还要决定删什么'),
  bi('Build an auditable small deduplication pipeline and test hash collisions, candidate recall, graph chaining and split priority.','实现可审计的小型去重流程，检查哈希碰撞、候选召回、图中链条与数据划分优先级。'),
  ['train-test-splits','data-leakage'],['data-mixtures','privacy-engineering'],['training data deduplication','ExactSubstr','NearDup','训练语料去重'],
  [bi('Specify the normalization and unit of duplication before removing records.','删除记录前明确正规化规则与重复单位。'),bi('Separate MinHash candidate generation from an exact similarity decision.','区分MinHash候选生成与精确相似度判定。'),bi('Audit how connected components and split priority can remove indirectly related documents.','审计连通分量与划分优先级如何删除间接关联文档。')],
  ['training-dedup-acl2022','training-dedup-privacy-icml2022'],
  bi('A matches B and B matches C above a threshold. Must A match C?','A与B、B与C都超过相似阈值，A与C也一定超过吗？'),
  [bi('No; thresholded similarity need not be transitive.','不一定；阈值相似关系未必具有传递性。'),bi('Yes, by the definition of Jaccard similarity.','一定，这是Jaccard定义保证的。'),bi('Yes, whenever hashes are collision-free.','只要哈希无碰撞就一定。')],
  bi('A connected-component policy adds transitive closure; it can group endpoints below the pairwise threshold.','连通分量策略取传递闭包，可能把直接相似度低于阈值的端点分到一组。'))]
 settings={}
 for topic,module,cls,formulas,kind,level,title,description,prereq,related,aliases,objectives,refs,q,opts,explanation in specs:
  settings[topic]=dict(module=module,testClass=cls,formulas=formulas,kind=kind,level=level,title=title,description=description,prerequisites=prereq,related=related,aliases=aliases,objectives=objectives,sources=[sources[k] for k in refs],quiz=dict(question=q,options=opts,answer=0,explanation=explanation))
 ids={l.split('|')[0] for l in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in l}
 for topic,s in settings.items():assert topic in ids and set(s['prerequisites']+s['related'])<=ids,(topic,set(s['prerequisites']+s['related'])-ids)
 with (P/'settings-013a.json').open('x') as f:json.dump(settings,f,ensure_ascii=False,indent=2);f.write('\n')
 for topic in settings:(P/'drafts-013a'/topic).mkdir(parents=True,exist_ok=False)
 print('Three contracts, six source objects (three new and three exact reuse); no publication.')
if __name__=='__main__':main()
