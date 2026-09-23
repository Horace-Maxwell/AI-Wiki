"""Create six fresh 014e editorial contracts from actually scoped readings.

No article registration/publication; refuses prior output and duplicate sources.
"""
import json
from pathlib import Path
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def bi(en, zh):
    return dict(en=en, zh=zh)


def main():
    target = P/'settings-014e.json'
    assert not target.exists(), 'Do not overwrite editorial contracts'
    old = json.loads(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e', "import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"], cwd=R, text=True))
    specs = [
        ('hogan-knowledge-graphs-v6-2021', 'Knowledge Graphs — arXiv v6', 'Aidan Hogan; Eva Blomqvist; Michael Cochez; Claudia d’Amato; Gerard de Melo; Claudio Gutierrez; José Emilio Labra Gayo; Sabrina Kirrane; Sebastian Neumaier; Axel Polleres; Roberto Navigli; Axel-Cyrille Ngonga Ngomo; Sabbir M. Rashid; Anisa Rula; Lukas Schmelzeisen; Juan Sequeda; Steffen Staab; Antoine Zimmermann', 'https://arxiv.org/pdf/2003.02320v6', 2021, 'paper',
         bi('Read PDF1 identity/version date, PDF2,13,25,50–51 text: inclusive definition, schema, interpretation, open/closed world, extraction and entity linking. No full-survey reading, empirical reproduction or diagram reuse.', '读PDF1身份/版本日期及2、13、25、50—51文本：包容定义、模式、解释、开放/封闭世界、抽取及实体链接。未读全综述、复现实验或复用图。')),
        ('rdf11-concepts-fixed-2014', 'RDF 1.1 Concepts and Abstract Syntax — 25 February 2014', 'W3C RDF Working Group', 'https://www.w3.org/TR/2014/REC-rdf11-concepts-20140225/', 2014, 'documentation',
         bi('Read extracted §1.7 entailment/equivalence/inconsistency, §3/3.1 terms and triples, §3.3 literal equality and §3.4 blank-node scope. Initial web opening also showed §1.1–1.5. Teaching core is not a complete parser, datatype validator or entailment implementation.', '读取提取文本§1.7蕴含/等价/不一致、§3/3.1项与三元组、§3.3字面量相等及§3.4空白节点作用域。初始网页还显示§1.1—1.5；教学核心不是完整解析器、类型校验器或推理实现。')),
        ('sparql11-query-fixed-2013', 'SPARQL 1.1 Query Language — 21 March 2013', 'W3C SPARQL Working Group', 'https://www.w3.org/TR/2013/REC-sparql11-query-20130321/', 2013, 'documentation',
         bi('Read §2 opening/2.1–2.2, §5.2 opening/5.2.1–5.2.2 and §15.3 duplicate solution semantics; adjacent OFFSET text also read. Implements structured BGP joins and projection only, without query parsing, FILTER, OPTIONAL, ordering or entailment.', '读取§2开头/2.1—2.2、§5.2开头/5.2.1—5.2.2及§15.3重复解语义，也读相邻OFFSET说明。只实现结构化BGP连接和投影，不含查询解析、FILTER、OPTIONAL、排序或蕴含。')),
        ('blink-emnlp-2020', 'Scalable Zero-shot Entity Linking with Dense Entity Retrieval', 'Ledell Wu; Fabio Petroni; Martin Josifoski; Sebastian Riedel; Luke Zettlemoyer', 'https://aclanthology.org/2020.emnlp-main.519.pdf', 2020, 'paper',
         bi('Read PDF1 identity and PDF2–3 text: given mentions, candidate retrieval/ranking, independent encoders, in-KB assumption and explicit exclusion of NIL prediction. No BERT training, speed claims or benchmark reproduction.', '读PDF1身份及2—3文本：给定提及、候选召回/排序、独立编码器、库内假设与明确不研究NIL预测。未训练BERT、核实速度成绩或复现基准。')),
        ('transe-nips-2013', 'Translating Embeddings for Modeling Multi-relational Data', 'Antoine Bordes; Nicolas Usunier; Alberto Garcia-Durán; Jason Weston; Oksana Yakhnenko', 'https://proceedings.neurips.cc/paper_files/paper/2013/file/1cecc7a77928ca8133fa24680a88d2f9-Paper.pdf', 2013, 'paper',
         bi('Read PDF1 identity and PDF2–3/5 text; viewed PDF3. Translation, L1/L2 norm, margin loss, head-or-tail corruption, unit entity constraint and raw/filtered evaluation. Original full-pair deterministic program differs from paper sampling/validation; no benchmark reproduction.', '读PDF1身份及2—3/5文本，实看3页。平移、L1/L2范数、间隔损失、首或尾损坏、单位实体约束及原始/过滤评估。原创全配对确定性程序不同于论文采样/验证流程，未复现基准。')),
        ('toutanova-chen-inference-2015', 'Observed versus latent features for knowledge base and text inference', 'Kristina Toutanova; Danqi Chen', 'https://aclanthology.org/W15-4007.pdf', 2015, 'paper',
         bi('Read PDF1 identity, PDF2/4–5 text and selected inverse-relation paragraphs on PDF1/3/8. Distinguishes observed features, training inputs, candidate domains and filtered metrics. Teaching baseline has two-hop counts, not the paper’s trained one-link model. No reported benchmark replicated.', '读PDF1身份、2/4—5文本，以及1/3/8页逆关系段落。区分观察特征、训练输入、候选域及过滤指标。教学基线用两跳计数，不是论文学习的一跳模型；未复现报告基准。')),
        ('distmult-iclr2015-v4', 'Embedding Entities and Relations for Learning and Inference in Knowledge Bases — arXiv v4', 'Bishan Yang; Wen-tau Yih; Xiaodong He; Jianfeng Gao; Li Deng', 'https://arxiv.org/pdf/1412.6575v4', 2015, 'paper',
         bi('Read PDF1 identity/version date and PDF3–4 text; viewed PDF4. Bilinear/diagonal scoring and margin training. Tutorial instead uses explicit labeled logistic training for a symmetry counterexample. No paper benchmark or rule-mining reproduction.', '读PDF1身份/版本日期及3—4文本，实看4页。双线性/对角评分及间隔训练。教程另用明确标签的逻辑损失训练展示对称反例，未复现论文基准或规则挖掘。')),
        ('complex-icml-2016', 'Complex Embeddings for Simple Link Prediction', 'Théo Trouillon; Johannes Welbl; Sebastian Riedel; Éric Gaussier; Guillaume Bouchard', 'https://proceedings.mlr.press/v48/trouillon16.pdf', 2016, 'paper',
         bi('Read PDF1 identity and PDF3–4 text; viewed PDF4. Complex conjugation, real score expansion (9–11), symmetric/antisymmetric components and model comparison table. No proof audit of universality, original benchmark reproduction or source-code reuse.', '读PDF1身份及3—4文本，实看4页。复共轭、实数评分展开式9—11、对称/反对称分量和模型比较表。未审核通用表示定理证明、复现原基准或复用源码。')),
    ]
    sources = {}
    for key, title, authors, url, year, kind, note in specs:
        assert not any(s['id'] == key or s['url'] == url for s in old), (key, url)
        sources[key] = dict(id=key, title=title, authors=authors, url=url, year=year, kind=kind, accessed='2026-09-23', note=note)
    rows = [
        ('knowledge-graphs', 'graph', 'KnowledgeGraph', 5, 'beginner', bi('Knowledge graphs: identities, claims and evidence', '知识图谱：身份、陈述与证据'), bi('Build a graph that preserves evidence and explains why a missing edge need not be false.', '构建保留证据的图，解释为什么缺失一条边不等于陈述为假。'), ['ontologies'], ['rdf-sparql', 'entity-linking', 'knowledge-graph-completion'], ['hogan-knowledge-graphs-v6-2021', 'rdf11-concepts-fixed-2014'],
         bi('Separate identifiers, labels, claims and supporting records; retain witnesses through a graph join.', '区分标识符、名称、陈述和支持记录，在图连接中保留路径证据。'), bi('A person works at a laboratory in a city. Does this establish that they live there?', '某人在城里的实验室工作，能由此确定他住在那里吗？'), [bi('No; the two edges do not supply a residence assertion.', '不能；两条边没有提供居住陈述。'), bi('Yes; every path means the same relation.', '能；所有路径都表示同一种关系。'), bi('Their name is enough to determine residence.', '姓名足以确定居住地。')]),
        ('rdf-sparql', 'rdf', 'RdfQuery', 6, 'intermediate', bi('RDF and SPARQL: match patterns, preserve bindings', 'RDF与SPARQL：匹配图模式，保留变量绑定'), bi('Evaluate a small basic graph pattern and distinguish graph sets from duplicate query answers.', '计算小型基本图模式，区分图的集合语义与查询结果中的重复行。'), ['knowledge-graphs'], ['ontologies', 'knowledge-graph-completion'], ['rdf11-concepts-fixed-2014', 'sparql11-query-fixed-2013'],
         bi('Explain typed terms, scoped blank nodes, repeated variables, joins and DISTINCT with exact examples.', '用具体例子解释带类型项、局部空白节点、重复变量、连接与DISTINCT。'), bi('Two different people share a name. SELECT returns only that name, without DISTINCT. How many rows remain?', '两个不同的人同名，只SELECT姓名而不加DISTINCT，会保留几行？'), [bi('Two matching solutions can project to two identical rows.', '两个匹配解可以投影成两行相同结果。'), bi('One; an RDF graph never permits duplicate projected rows.', '一行；RDF图不允许投影后重复。'), bi('Zero; equal labels make the graph inconsistent.', '零行；名称相等会让图不一致。')]),
        ('entity-linking', 'linking', 'EntityLinking', 6, 'intermediate', bi('Entity linking: which Mercury does this mention mean?', '实体链接：这处Mercury指的是谁？'), bi('Use aliases and context to rank candidates, then separate missing candidates from uncertain decisions.', '用别名和上下文排序候选，分清候选缺失与决策不确定。'), ['information-extraction', 'tf-idf'], ['knowledge-graphs', 'two-tower-models'], ['blink-emnlp-2020', 'hogan-knowledge-graphs-v6-2021'],
         bi('Distinguish mention detection, candidate recall, disambiguation and abstention; compute a transparent baseline.', '区分提及检测、候选召回、消歧和拒绝决策，计算透明基线。'), bi('The correct entity is absent from every candidate. Can a reranker choose it?', '正确实体未进入任何候选，重排器还能选中它吗？'), [bi('No; improve retrieval or return an explicit failure/abstention.', '不能；需要改进召回或明确返回失败/拒绝决策。'), bi('Yes; sorting changes candidate membership.', '能；排序会改变候选成员。'), bi('A confidence threshold creates the missing entity.', '置信阈值会生成缺失实体。')]),
        ('knowledge-graph-completion', 'completion', 'CompletionProtocol', 6, 'intermediate', bi('Knowledge graph completion: what does a filtered rank measure?', '知识图谱补全：过滤排名究竟衡量什么？'), bi('Score missing links, compute raw and filtered ranks, and inspect false negatives and ties.', '为缺失链接评分，计算原始与过滤排名，检查假负例和并列分数。'), ['knowledge-graphs'], ['transe', 'knowledge-graph-embeddings'], ['transe-nips-2013', 'toutanova-chen-inference-2015'],
         bi('Keep held-out facts out of feature construction while using declared known positives for evaluation filtering.', '让留出事实远离特征构造，同时按明示协议用已知正例过滤评估候选。'), bi('Why can filtered rank improve without a changed model?', '模型没变，过滤排名为什么还能提高？'), [bi('Other known correct answers are removed from competing candidates.', '其他已知正确答案从竞争候选中移除了。'), bi('The test labels must have trained the scoring function.', '测试标签一定训练了评分函数。'), bi('Filtering proves every remaining candidate is false.', '过滤能证明剩下的每个候选为假。')]),
        ('transe', 'transe', 'TransE', 7, 'advanced', bi('TransE: train relations as translations', 'TransE：把关系训练成平移'), bi('Optimize a margin loss, normalize entities and measure the geometric cost of two different tails.', '优化间隔损失、归一化实体，测量同一关系指向两个不同尾实体的几何代价。'), ['knowledge-graph-completion', 'gradient-descent'], ['knowledge-graph-embeddings'], ['transe-nips-2013', 'complex-icml-2016'],
         bi('Derive the norm-distance gradient and one-to-many limitation; distinguish training fit from prediction evidence.', '推导范数距离梯度与一对多限制，区分训练拟合和预测证据。'), bi('Can the same vector h+r equal two distinct tail vectors exactly?', '同一个向量h+r能同时精确等于两个不同尾向量吗？'), [bi('No; exact equalities would make the two tail vectors equal.', '不能；两个精确等式会迫使尾向量相等。'), bi('Yes; increasing the training steps changes equality.', '能；增加训练步数会改变相等关系。'), bi('Yes; a negative sample makes the geometry irrelevant.', '能；有负例后几何就不重要了。')]),
        ('knowledge-graph-embeddings', 'embeddings', 'RelationalEmbeddings', 7, 'advanced', bi('Knowledge graph embeddings: can a score tell direction?', '知识图谱嵌入：评分能分清方向吗？'), bi('Train DistMult and ComplEx on a directional counterexample and check their gradients.', '在方向性反例上训练DistMult与ComplEx，并核对梯度。'), ['vector-spaces', 'gradient-descent', 'knowledge-graphs'], ['transe', 'knowledge-graph-completion'], ['distmult-iclr2015-v4', 'complex-icml-2016'],
         bi('Derive DistMult symmetry and the real expansion of ComplEx, then test the consequence on opposite labels.', '推导DistMult对称性及ComplEx实数展开，用相反标签检验后果。'), bi('With shared entity vectors, can DistMult assign different scores to (a,r,b) and (b,r,a)?', '共享实体向量时，DistMult能给(a,r,b)和(b,r,a)不同评分吗？'), [bi('No; the real elementwise product is unchanged by swapping endpoints.', '不能；实数逐项乘积在交换端点后不变。'), bi('Yes; more dimensions remove this symmetry.', '能；增加维度会消除对称性。'), bi('Yes; any learned score is directional.', '能；学到的评分都有方向性。')]),
    ]
    ids = {line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
    settings = {}
    for topic, module, cls, formulas, level, title, description, prerequisites, related, refs, objective, question, options in rows:
        assert set([topic, *prerequisites, *related]) <= ids
        settings[topic] = dict(module=module, testClass=cls, kind='concept', formulas=formulas, level=level, title=title, description=description, prerequisites=prerequisites, related=related, aliases=[topic.replace('-', ' '), title['zh'].split('：')[0]], objectives=[objective], sources=[sources[s] for s in refs], quiz=dict(question=question, options=options, answer=0, explanation=options[0]))
    with target.open('x') as f:
        json.dump(settings, f, ensure_ascii=False, indent=2); f.write('\n')
    for topic in settings:
        (P/'drafts-014e'/topic).mkdir(parents=True, exist_ok=True)
    print('Six contracts, eight scoped sources; no drafts assembled or published.')


if __name__ == '__main__':
    main()
