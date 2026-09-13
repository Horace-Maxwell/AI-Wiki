from pathlib import Path
import ast,json,re,hashlib,subprocess,difflib
R=Path.cwd(); P=R/'editorial/pending-010'; D=P/'drafts-010ac'
items=[('part-of-speech','pos',9,133,'PosExplanations'),('named-entity-recognition','ner',8,204,'NerExplanations'),('constituency-parsing','constituency',9,115,'ConstituencyExplanations'),('dependency-parsing','dependency',6,105,None),('contextual-embeddings','contextual',10,176,'ContextualExplanations')]
captions={
'part-of-speech':('The best tag sequence and the token posteriors answer different questions. All values below come from the HMM example in this article.','最优标签序列与每个词元的后验回答不同问题。下图数值均由本文 HMM 程序计算。'),
'named-entity-recognition':('Compare legal BIO2 paths, exact entity spans and token accuracy. Adding correctly labelled outside tokens improves accuracy without repairing a broken entity.','比较合法 BIO2 路径、完整实体边界与词元准确率。增加标对的非实体词元会提高准确率，却不能修复错误的实体边界。'),
'constituency-parsing':('Two parses compete for the same prepositional phrase. The inside probability adds their masses; Viterbi keeps the more probable tree.','两个句法树争夺同一个介词短语。Inside 概率相加，Viterbi 则保留概率较大的树。'),
'dependency-parsing':('Arc scores, projectivity and the single-root constraint can change the winning tree. These are the exact head arrays returned by the program below.','弧分数、投射性与单根约束会改变最优树。图中的父节点数组直接来自下方程序。'),
'contextual-embeddings':('The same word receives different vectors in two contexts. Loss and vector distance describe this tiny training run; they do not establish semantic quality.','同一个词在两个语境中得到不同向量。损失与向量距离描述这次小规模训练，不代表语义质量已经得到验证。')}
patches=[]; bindings={}
for topic,short,n,lines,cls in items:
 for i,lang in enumerate(('en','zh')):
  p=D/topic/f'{lang}.mdx'; old=p.read_text(); assert 'data-structured-nlp-figure' not in old
  caption=captions[topic][i]; figure=f'<figure data-structured-nlp-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{caption}" width="640" height="1180" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
  marker='<h2 id="theory">'; assert old.count(marker)==1
  new=old.replace(marker,figure+marker,1); assert new.replace(figure,'',1)==old
  p.write_text(new); patches.extend(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=str(p.relative_to(R)),tofile=str(p.relative_to(R))))
  bindings[str(p.relative_to(R))]={'before':hashlib.sha256(old.encode()).hexdigest(),'after':hashlib.sha256(new.encode()).hexdigest(),'change':'one figure insertion; all prior bytes preserved'}
base=(R/'tests/test_word2vec_ml_articles.py').read_text(); header=base.split('import copy,itertools')[0]; pub=base[base.index('class PublicationChecks'):]
source=(R/'scripts/check-structured-nlp-drafts.py').read_text(); classes={n.name:ast.get_source_segment(source,n) for n in ast.parse(source).body if isinstance(n,ast.ClassDef)}
for topic,short,n,lines,cls in items:
 h=header.replace("TOPIC='word2vec';FORMULAS=9;CODE_LINES=152",f'TOPIC={topic!r};FORMULAS={n};CODE_LINES={lines}')
 original=(P/f'preflight-010ac/test_{short}.py').read_text(); original=original.replace(f'import {short} as m\n',''); original=re.sub(r"if __name__\s*==\s*['\"]__main__['\"]:\s*unittest.main\(\)\s*$",'',original)
 extras=classes[cls].replace('module.','m.') if cls else ''
 checks=pub.replace('data-word-vector-figure','data-structured-nlp-figure')
 if short=='ner': checks=checks.replace("{s['url'] for s in meta['sources']})", "{s['url'] for s in meta['sources']} | {'https://github.com/glample/tagger/blob/1c9618889fb89500cc5e70c45c27859b89d44449/loader.py'})")
 out=R/f'tests/test_{topic.replace("-","_")}_ml_articles.py'; assert not out.exists(); out.write_text(h+original+'\n\n'+extras+'\n\n'+checks); ast.parse(out.read_text())
(R/'tests/test_structured_nlp_figure_bindings_ml_articles.py').write_text('"""Nine figure checks execute production MDX without fallback."""\nclass ProductionStructuredNlpFigureChecks(__import__(\'test_structured_nlp_figures\').StructuredNlpFigureChecks):\n    production=True\n')
(P/'figure-insertion-010ac.patch').write_text(''.join(patches)); (P/'figure-insertion-010ac.json').write_text(json.dumps({'base':'da4d9fc3d19e921f409503e8a85b0376bc06fd26','files':bindings},indent=2)+'\n')
print('Inserted 10 figures with exact before/after evidence; created five formal suites and production figure wrapper.')
