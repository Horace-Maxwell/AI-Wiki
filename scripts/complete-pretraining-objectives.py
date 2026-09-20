"""Preserve and complete only the learning-objective metadata rejected by stage QA."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';A=P/'draft-revisions-012i/learning-objectives';A.mkdir(parents=True,exist_ok=False)
extra={
'encoder-decoder-llm': [('Explain why full source visibility is compatible with causal target prediction.','解释源完全可见为何与目标因果预测相容。'),('Separate encoder reuse from target KV caching and recognize when changing the source invalidates a cache.','区分编码器复用与目标KV缓存，判断改变源时哪些缓存失效。')],
'bert':[('Compute expected selection, explicit-mask and unchanged-token rates with their correct denominators.','用正确分母计算选中、显式mask及词元不变的期望比例。'),('Explain why a random-negative sampling label is not a complete semantic judgment.','解释随机负例采样标签为何不是完整语义判断。')],
'gpt':[('Derive the logistic optimum and the fixed-rule posterior without conflating their learning mechanisms.','推导逻辑模型最优值与固定规则后验，不混淆两种学习机制。'),('Distinguish protocol claims in the original GPT, GPT-2 and GPT-3 reports.','区分原GPT、GPT-2及GPT-3报告中的实验过程主张。')],
't5':[('Distinguish the baseline independent-token corruption from the final span-corruption recipe.','区分基线独立词元破坏与最终片段破坏配置。'),('Compare sentinel targets with full-document reconstruction and state the EOS counting convention.','比较哨兵目标与全文重建，并说明EOS计数约定。')],
'pretraining-objectives':[('Decompose conditional log loss into irreducible uncertainty and model mismatch.','将条件对数损失分为不可约不确定性与模型偏差。'),('Use conditional mutual information to quantify dependence lost by independent missing-token predictions.','用条件互信息量化独立缺失词元预测丢失的依赖。')],
'next-token-prediction':[('Distinguish independent-document packing from a continuous-stream objective.','区分独立文档打包与连续流目标。'),('Explain why local normalization also needs termination to define probabilities over finite documents.','解释在有限文档上定义概率为何除局部归一化外还需要终止。')],
'masked-language-modeling':[('Construct a compatible-conditional counterexample whose normalized PLL changes the original joint.','构造条件相容但PLL重新归一化改变原联合的反例。'),('Explain why tokenization units and candidate coverage limit a pseudo-perplexity or reranking claim.','解释词元单位与候选覆盖为何限制伪困惑度或重排结论。')]}
def sha(b):return hashlib.sha256(b).hexdigest()
settings=P/'settings-012i.json';data=json.loads(settings.read_text());records={}
for topic,pairs in extra.items():
 path=P/'drafts-012i'/topic/'metadata.json';before=path.read_bytes();meta=json.loads(before);shutil.copy2(path,A/(topic+'.metadata.json'))
 assert meta[topic]['objectives']==data[topic]['objectives'] and len(data[topic]['objectives'])==1
 data[topic]['objectives'] += [dict(en=en,zh=zh) for en,zh in pairs];meta[topic]['objectives']=data[topic]['objectives'];after=(json.dumps(meta,ensure_ascii=False,indent=2)+'\n').encode();path.write_bytes(after)
 records[str(path.relative_to(R))]=dict(before=sha(before),after=sha(after),original=str((A/(topic+'.metadata.json')).relative_to(R)))
before=settings.read_bytes();shutil.copy2(settings,A/'settings-original.json');after=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode();settings.write_bytes(after)
records[str(settings.relative_to(R))]=dict(before=sha(before),after=sha(after),original=str((A/'settings-original.json').relative_to(R)))
for name in ['checkpoint-012i-integrated.json','draft-validation-012i-integrated.json','draft-tests-012i-integrated.txt','figure-tests-012i-integrated.txt','schema-stage-012i.json']:
 shutil.move(P/name,A/name)
for path in P.glob('stage-012i-reviewed-*.txt'):shutil.move(path,A/path.name)
(A/'correction.json').write_text(json.dumps(dict(reason='First full candidate validation rejected all seven guides: each had one objective while production requires at least two. Added two concrete bilingual objectives per topic. No article, formula, code, source or figure bytes changed.',scope='Append-only learning-objective metadata; prior hashes, original metadata and all seven candidate logs retained. Original draft reports remain historical; actual metadata checks must run again.',files=records),ensure_ascii=False,indent=2)+'\n')
print('Seven guides now have three concrete objectives; old metadata and failed candidate checks preserved.')
