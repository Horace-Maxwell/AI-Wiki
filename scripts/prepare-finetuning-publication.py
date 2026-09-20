"""Prepare formal 013d checks and guarded candidate publication once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';settings=json.loads((P/'settings-013d.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]+'from collections import defaultdict\n'
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
count=11
for (topic,data),alias in zip(settings.items(),['ins','sf','lr','qu','ad','pt']):
 lines=len((P/f"preflight-013d/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-013')
 algorithm=node('editorial/pending-013/preflight-013d/test_prototypes.py',data['testClass']);algorithm=algorithm.replace('c,m,r,o=qu.quantize_scales','c,center,r,o=qu.quantize_scales');algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==89,count
write('tests/test_finetuning_figure_bindings_ml_articles.py','''"""Eleven independent adaptation/geometry checks execute production MDX."""
class ProductionFinetuningFigureChecks(__import__('test_finetuning_figures').FinetuningFigureChecks):
    production=True
''')
methods={'instruction-tuning': 'Single AI author read FLAN v1 PDF3/4 and section2 opening; T0 v1 PDF4/5 task taxonomy/templates. Seven paired equations and four explained exercises. Original lexical bit-task classifier, exact input-only ceiling, template feature equality, unknown words/XOR, all coefficient finite differences. Explicit hand-designed features, not a pretrained model or universal unseen-task result.', 'supervised-finetuning': 'Single AI author additionally viewed InstructGPT v1 PDF6 sections3.1/3.2 and read selected subsequent text; Li/Liang ACL2021 PDF4/5 conditional likelihood and prefix method. Seven paired equations and four explained exercises. Original shifted response-mask bigram training, EOS, token/example weights, all25 derivatives and analytic.5/.6 optima. Prompt loss mask not input deletion; no packing/padding or full-model training.', 'lora': 'Single AI author read LoRA v2 PDF4/5 sections4.1/4.2 and Houlsby ICML2019 PDF2/3. Seven paired equations and four explained exercises. Actual factor optimization, all gradients including scale.7, frozen base, merge equality on new inputs, zero-factor failure and known SVD tail losses. Identity-design squared-loss oracle only; no unconditional latency or rank guarantee.', 'qlora': 'Single AI author read QLoRA v1 PDF4/5 section3 and AppendixE16 numerical code values; LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original NF4 nibble packing, nearest-code oracle, zero/odd blocks, frozen-code factor training, SVD bound and all factor gradients. Uniform integer scale proxy explicitly not FP8; float64 teaching, no BF16/paging/GPU benchmark.', 'adapters': 'Single AI author viewed Houlsby ICML2019 PDF2/3 Figure2 and sections2/2.1, plus LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original trained tanh residual, all parameter/input derivatives, exact initial identity, affine least-squares baseline,49-point grid and nonaffinity counterexample. Distinguishes module/internal skip from outer residual and additional LayerNorm/head; no BERT replication.', 'prompt-tuning': 'Single AI author viewed Lester EMNLP2021 PDF2/3 sections2/2.1 and Li/Liang ACL2021 PDF4/5 sections3.3/4.1–4.3. Seven paired equations and four explained exercises. Actual prompt training through fixed attention, all six finite-difference gradients, key/value paths, frozen33 weights, positions and zero-prompt checks. Teacher soft labels on random3D model, no T5 or language-transfer claim.'}
cn=['核指令条件、模板与任务留出、已知词特征捷径和.75无指令上限；不冒充LLM泛化。', '核目标移位、回答掩码含EOS、词元/样本权重、25梯度和.5/.6极限；提示仍作条件。', '核增量秩、随机A/零B、双零停滞、尺度梯度、冻结与合并、SVD界的单位设计假设。', '核NF4事实数值、真实半字节打包、尺度与全零/奇数边界、冻结因子训练；代理不是FP8，理论位数不是内存实测。', '核内外残差、tanh梯度/Jacobian、仿射基线、49点网格与非仿射反例；另训归一化/任务头条件明确。', '核输入提示与各层前缀、固定query的单层假设、键值双路径梯度、33冻结权重及6提示参数；合成教师非自然语言迁移。']
s=(R/'scripts/publish-training-data-013a.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS={}\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('013a','013d'),('==41','==77'),('==47','==89'),('==18','==36'),('all three teaching','all six teaching'),('test_training_data_figures','test_finetuning_figures'),('test_training_data_figure_bindings','test_finetuning_figure_bindings'),("len(rows)==3 and len(seen)==6 and reused=={'scaling-hoffmann-2022-v1','scaling-kaplan-2020-v1','pretraining-gpt3-neurips2020'}","len(rows)==7 and len(seen)==8 and reused=={'ouyang-instructgpt-2022-v1'}"),('Registered three topics and three new sources; reused three unchanged objects','Registered six topics and seven new sources; one exact existing object reused')]:s=s.replace(a,b)
s=s.replace("'render-training-data-examples.py'","'render-finetuning-examples.py','render-training-data-examples.py'")
s=s.replace("front['kind']==('engineering' if topic=='data-deduplication' else 'concept')","front['kind']=='concept'")
s=s.replace('and18 responsive','and36 responsive').replace('Six final Chinese-mobile/English-desktop','Twelve Chinese-mobile/English-desktop').replace('18响应式','36响应式').replace('实看6张','核查12张')
s=s.replace('SOURCE_LOCATORS={}', 'SOURCE_LOCATORS='+repr({'supervised-finetuning':{'ouyang-instructgpt-2022-v1':'Existing Source/access date preserved; additionally viewed PDF6 sections3.1/3.2 demonstration/RM/PPO and user-based split/deduplication, plus selected text310–390. No model reproduction.'}}))
s=s.replace("SOURCE_LOCATORS.get(topic,{}).get(s['id'],s['note']['en'])", "(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])")
s=s.replace('9 numeric/geometry','11 numeric/geometry').replace('9数值/几何','11数值/几何')
s=s.replace('Twelve Chinese-mobile/English-desktop screenshots actually inspected.', 'Twelve selected captures checked:seven final directly viewed,five byte-identical to previously viewed images.')
s=s.replace('核查12张最终中文手机/英文桌面图', '核查12张图：7张最终图实看、5张与已看图SHA相同')
write('scripts/publish-finetuning-013d.py',s)
s=(R/'scripts/validate-training-data-stage.py').read_text()
for a,b in [('013a','013d'),('publish-training-data','publish-finetuning'),('test_training_data_figures','test_finetuning_figures'),('test_training_data_figure_bindings','test_finetuning_figure_bindings'),('==47','==89'),("'formalTests':47","'formalTests':89"),(';47 tests',';89 tests')]:s=s.replace(a,b)
s=s.replace("'render-training-data-examples.py'","'render-finetuning-examples.py','render-training-data-examples.py'")
write('scripts/validate-finetuning-stage.py',s)
print('Six formal suites plus eleven figure checks;89 expected.')
