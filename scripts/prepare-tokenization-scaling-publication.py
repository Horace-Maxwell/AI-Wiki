"""Create 012j formal suites and strict stage tools once; no publication."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
settings=json.loads((P/'settings-012j.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
count=10
for (topic,data),alias in zip(settings.items(),['bpe','spdemo','unigram','scaling']):
 lines=len((P/f"preflight-012j/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012j/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 helper=node('editorial/pending-012/preflight-012j/test_prototypes.py','enumerate_paths') if topic=='tokenizer-unigram' else ''
 text=h+'import random\n\n'+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==61,count
write('tests/test_tokenization_scaling_figure_bindings_ml_articles.py','''"""Ten numeric and geometry checks execute the actual production MDX."""
class ProductionTokenizationScalingFigureChecks(__import__('test_tokenization_scaling_figures').TokenizationScalingFigureChecks):
    production=True
''')
methods={
'tokenizer-bpe':'Single AI author checked Sennrich section 3.2/Algorithm 1, Kudo section 3.1 and fixed subword-nmt encode lines 276–338. Six paired equations and four explained exercises; weighted counts, overlap counterexample, ranked application, exhaustive covered-alphabet roundtrips and character versus byte coverage. Original code uses the paper four-word fixture; no translation replication.',
'sentencepiece':'Single AI author checked SentencePiece sections 2 and 3.1–3.5, fixed normalization docs/proto options and versioned Python API. Six paired equations and four explained exercises; actual official 0.2.1 library trains three tiny models, verifies normalized versus raw recovery, model-local IDs, unknown characters and serialized reload. No all-Unicode reversibility or throughput claim; local macOS execution only.',
'tokenizer-unigram':'Single AI author checked Kudo sections 3.1–3.4/equations 6–7 and the SentencePiece pipeline. Seven paired equations and four explained exercises; independent exhaustive paths check marginal, Viterbi and expected counts; fixed-vocabulary EM hand update and monotonicity; tempered sampling. No EOS/length model, full vocabulary pruning or NMT reproduction.',
'scaling-laws':'Single AI author checked Kaplan v1 Figure 1/Table 1/sections 2.2–3.2 and Hoffmann v1 sections 2–3.3/equations 2–3. Seven paired equations and four explained exercises; synthetic floor fit, normal equations, parameter-unit conversion, withheld sizes, regime change and deletion sensitivity. Zero-floor comparison changes objective as well as floor. No LLM training, universal exponent or confidence-interval claim.'}
cn=[
'核词频加权、aaa重叠计数与替换差异、rank顺序、词界版本和已覆盖字符穷举往返；代码原创，四词fixture注明论文出处，未复现翻译。',
'真实0.2.1官方库训练48记录/三模型，核正规化损失、identity与独立空白参数、模型局部ID、未知雪及序列化重载；未声称全部Unicode可逆或吞吐性能。',
'核路径乘积/边缘和/后验、前后向期望计数、单步EM与单调性、指数采样；不把Z当完整全字符串模型，不冒称实现全部词表剪枝。',
'核nat/token与参数单位、拟合下限、六点拟合两点留出、改变条件的误差及删点敏感性；对照同时改变目标与下限，不冒称95%区间或真实大模型成绩。']
locators={'sentencepiece':{'tokens-sentencepiece-emnlp2018':'Read sections 2 and 3.1–3.4 with PDF2/3 actually viewed; additionally read section 3.5 text lines221–253 on self-contained model vocabulary, compiled normalization and Protocol Buffers. No throughput reproduction.'}}
s=(R/'scripts/publish-position-models-012h.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('012h','012j'),('==87','==53'),('==99','==61'),('==36','==24'),('render-position-models-examples','render-tokenization-scaling-examples'),('test_position_models_figures','test_tokenization_scaling_figures'),('test_position_models_figure_bindings','test_tokenization_scaling_figure_bindings'),("len(rows)==8 and len(seen)==10 and reused=={'attention-original-v5','contextual-bert-2019-scoped'}","len(rows)==8 and len(seen)==8 and not reused"),('Registered six topics and eight new sources; reused two unchanged existing sources','Registered four topics and eight new sources'),('Source/library material is not executed or copied.','Cached upstream source is not executed or copied; the official pinned SentencePiece package is used.')]:s=s.replace(a,b)
a=s.index("'checks':CHECKS[topic]+");b=s.index("\n            'files':",a)
s=s[:a]+"'checks':CHECKS[topic]+["+repr(dict(en='Four computed SVG variants per topic; 10 numeric/geometry tests and 24 responsive cases passed. Eight Chinese-mobile/English-desktop figure screenshots actually viewed. Full article acceptance recorded separately.',zh='每题四张计算SVG，10数值/几何检查和24响应式组合通过；实看8张中文手机/英文桌面图，完整文章页面验收另记。'))+"],"+s[b:]
s=s.replace("'render-tokenization-scaling-examples.py','render-codecs", "'render-tokenization-scaling-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs")
s=s.replace("shutil.copyfile(ROOT/'package.json',stage/'package.json')", "shutil.copyfile(ROOT/'package.json',stage/'package.json')\n    shutil.copyfile(ROOT/'requirements-examples.txt',stage/'requirements-examples.txt')")
write('scripts/publish-tokenization-scaling-012j.py',s)
s=(R/'scripts/validate-position-models-stage.py').read_text()
for a,b in [('012h','012j'),('publish-position-models','publish-tokenization-scaling'),('test_position_models_figures','test_tokenization_scaling_figures'),('test_position_models_figure_bindings','test_tokenization_scaling_figure_bindings'),('render-position-models-examples','render-tokenization-scaling-examples'),('==99','==61'),("'formalTests':99","'formalTests':61"),(';99 tests',';61 tests')]:s=s.replace(a,b)
s=s.replace("'render-tokenization-scaling-examples.py','render-codecs", "'render-tokenization-scaling-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs")
s=s.replace("R/'package-lock.json',Path(__file__)","R/'package-lock.json',R/'requirements-examples.txt',Path(__file__)")
write('scripts/validate-tokenization-scaling-stage.py',s)
print('Four formal suites plus 10 figure checks; 61 expected, no publication.')
