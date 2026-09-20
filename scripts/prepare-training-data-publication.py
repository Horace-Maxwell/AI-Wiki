"""Prepare 013a formal suites and candidate publication; preserve engineering kind."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';settings=json.loads((P/'settings-013a.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
count=9
for (topic,data),alias in zip(settings.items(),['cb','mix','dedup']):
 lines=len((P/f"preflight-013a/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(data['kind']))
 algorithm=node('editorial/pending-013/preflight-013a/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==47,count
write('tests/test_training_data_figure_bindings_ml_articles.py','''"""Nine independent semantics/geometry checks execute production MDX."""
class ProductionTrainingDataFigureChecks(__import__('test_training_data_figures').TrainingDataFigureChecks):
    production=True
''')
methods={
'compute-optimal-training':'Single AI author reused Kaplan v1 Table1/compute conditions and read Hoffmann v1 PDF7/equation4/section3.4. Seven paired equations and four explained exercises. Original analytic allocation, log-size finite differences, dense-grid oracle, model/token caps and separate lifetime-cost search. Continuous teaching units; token caps do not automatically bound unique data. No hardware or large-model replication.',
'data-mixtures':'Single AI author read DoReMi section2/equation1/Algorithm1, viewed PDF3/4, and additionally read GPT3 conference section2.2. Seven paired equations and four explained exercises. Exact two-domain Bernoulli training, analytic fixed-mixture optimum, independent gradient checks, tokenwise clipping versus mean excess, stable log-weight boundary and domain trade-offs. Known synthetic reference, same-capacity retraining; no larger-model transfer claim.',
'data-deduplication':'Single AI author read Lee ACL2022 sections4–5/PDF3–5 and Kandpal ICML2022 PDF3/6 plus selected section6 text. Seven paired equations and four explained exercises. Original seven-record pipeline, forced hash collision, all-permutation MinHash identity, candidate verification/all-pairs audit, nontransitive chain and validation-first representative. Engineering article; no corpus-scale replication or formal privacy guarantee.'}
cn=[
'核C=6ND的口径、正系数曲面求导、连续单位、N/D上限、密网格与预算守恒；全生命周期2NI为原创简化，不冒充真实服务优化。',
'核文档/词元份额、单参数解析最优、逐token截断与平均差异、时间平均权重、零权重稳定性和各域取舍；均匀基线仍有竞争力，不声称大模型迁移。',
'核原文/正规化相等、强制碰撞仍核对文本、随机排列恒等式、候选与阈值分工、.75/.75/.5链条删除及划分优先；保留engineering类型，不作隐私保证。']
locators={
'compute-optimal-training':{'scaling-hoffmann-2022-v1':'Original Source object preserved; additionally viewed PDF7/equation4 and section3.4 this batch. Existing PDF6 fitted surface and Kaplan cost scope reused. New constrained/lifetime examples are original, not paper replication.'},
'data-mixtures':{'pretraining-gpt3-neurips2020':'Original Source object/access date preserved; additionally read section2.2 text lines150–178 on reference corpora added to filtered web text and fuzzy deduplication within/across datasets. No mixing-weight performance claim.'}}
s=(R/'scripts/publish-tokenization-scaling-012j.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('pending-012','pending-013'),('012j','013a'),('==53','==41'),('==61','==47'),('==24','==18'),('render-tokenization-scaling-examples','render-training-data-examples'),('test_tokenization_scaling_figures','test_training_data_figures'),('test_tokenization_scaling_figure_bindings','test_training_data_figure_bindings'),('len(rows)==8 and len(seen)==8 and not reused',"len(rows)==3 and len(seen)==6 and reused=={'scaling-hoffmann-2022-v1','scaling-kaplan-2020-v1','pretraining-gpt3-neurips2020'}"),('Registered four topics and eight new sources','Registered three topics and three new sources; reused three unchanged objects'),('Cached upstream source is not executed or copied; the official pinned SentencePiece package is used.','Cached upstream source is not executed or copied; all three teaching programs are original.')]:s=s.replace(a,b)
s=s.replace("front['kind']=='concept'", "front['kind']==('engineering' if topic=='data-deduplication' else 'concept')")
a=s.index("'checks':CHECKS[topic]+");b=s.index("\n            'files':",a)
s=s[:a]+"'checks':CHECKS[topic]+["+repr(dict(en='Four computed SVG variants per topic;9 numeric/geometry tests and18 responsive cases passed. Six final Chinese-mobile/English-desktop screenshots actually inspected. Full article acceptance recorded separately.',zh='每题四张计算SVG，9数值/几何与18响应式组合通过；实看6张最终中文手机/英文桌面图，完整页面验收另记。'))+"],"+s[b:]
write('scripts/publish-training-data-013a.py',s)
s=(R/'scripts/validate-tokenization-scaling-stage.py').read_text()
for a,b in [('pending-012','pending-013'),('012j','013a'),('publish-tokenization-scaling','publish-training-data'),('test_tokenization_scaling_figures','test_training_data_figures'),('test_tokenization_scaling_figure_bindings','test_training_data_figure_bindings'),('render-tokenization-scaling-examples','render-training-data-examples'),('==61','==47'),("'formalTests':61","'formalTests':47"),(';61 tests',';47 tests')]:s=s.replace(a,b)
write('scripts/validate-training-data-stage.py',s)
print('Three formal suites plus nine figure checks;47 expected, engineering kind preserved.')
