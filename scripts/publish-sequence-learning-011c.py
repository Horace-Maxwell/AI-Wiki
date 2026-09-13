"""One-time 011c registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('machine-translation', 'seq2seq', 'teacher-forcing', 'exposure-bias')
METHODS={'machine-translation': 'Single AI author checked six paired equations, four explained exercises and the engineering workflow against scoped Brown Model1 and visually checked BLEU definitions, with Sutskever conditional generation. Independent alignment enumeration, fixed-length normalization, repeated-position responsibilities,0.21 marginal, row updates, empty/zero-probability cases and nonidentifiability checked. Output-order equality exposes the lexical component limit; no full translator or benchmark reproduction claimed.', 'seq2seq': 'Single AI author checked six paired equations and four explained exercises against scoped Sutskever v3 and Bengio prefix selection. Original tanh model distinguished from multilayer LSTM. Every source/target parameter checked by central differences, including unequal-length pairs; sequence probability, token weighting, empty input, finite exhaustive beam reference and EOS/cap distinction verified. Training15/15 is limited to15 invented strings; length4 remains an exercise, not measured generalization.', 'teacher-forcing': 'Single AI author checked six paired equations and four explained exercises against conditional sequence likelihood and scoped scheduled-sampling training/inference discussion. Verified BOS shift, EOS loss, padding invariance, token-versus-sentence weighting, future-target nonleakage and every full BPTT derivative. Same forward pass but embedding gradient difference0.018125 demonstrates that teacher forcing does not imply hidden-state detachment. Likelihood identity and generation behavior retain their separate assumptions.', 'exposure-bias': 'Single AI author checked six paired equations and four explained exercises against Bengio sampling, Huszar v1 two-symbol critique and scoped He v10 open-ended generation findings. Independent Markov-path and replacement-coin enumeration verify accumulation/recovery/periodic boundaries and fixed-fair-first-marginal sampled-prefix counterexample. Current deviation is not historical error occurrence; sampled-prefix r is opposite the source truth probability. Undefined ratios, gold NLL and label dependence checked. No argmax theorem, universal error law or real-model replication claimed.'}
CHECKS={'machine-translation': [{'en': 'Single AI author checked six paired equations, four explained exercises and the engineering workflow against scoped Brown Model1 and visually checked BLEU definitions, with Sutskever conditional generation. Independent alignment enumeration, fixed-length normalization, repeated-position responsibilities,0.21 marginal, row updates, empty/zero-probability cases and nonidentifiability checked. Output-order equality exposes the lexical component limit; no full translator or benchmark reproduction claimed.', 'zh': '单AI作者核对六组公式、四解释习题和工程流程，依据限定Brown Model1、实际查看的BLEU定义及Sutskever条件生成。独立对齐枚举、固定长度归一化、重复位置责任、0.21边缘、行更新、空句/零概率和不可识别性已检。词序同分揭示词汇组件限制，不冒充完整翻译器或基准复现。'}], 'seq2seq': [{'en': 'Single AI author checked six paired equations and four explained exercises against scoped Sutskever v3 and Bengio prefix selection. Original tanh model distinguished from multilayer LSTM. Every source/target parameter checked by central differences, including unequal-length pairs; sequence probability, token weighting, empty input, finite exhaustive beam reference and EOS/cap distinction verified. Training15/15 is limited to15 invented strings; length4 remains an exercise, not measured generalization.', 'zh': '单AI作者核六组公式和四解释习题，来源限定Sutskever v3与Bengio前缀选择。原创tanh模型与多层LSTM分清。所有源/目标参数经中心差分核验，包括不等长配对；序列概率、词元加权、空输入、有限穷举束参照及EOS/上限区分已检。15/15只覆盖15条虚构训练串，长度4仍为练习，不冒称泛化成绩。'}], 'teacher-forcing': [{'en': 'Single AI author checked six paired equations and four explained exercises against conditional sequence likelihood and scoped scheduled-sampling training/inference discussion. Verified BOS shift, EOS loss, padding invariance, token-versus-sentence weighting, future-target nonleakage and every full BPTT derivative. Same forward pass but embedding gradient difference0.018125 demonstrates that teacher forcing does not imply hidden-state detachment. Likelihood identity and generation behavior retain their separate assumptions.', 'zh': '单AI作者核六组公式和四解释习题，依据条件序列似然及限定scheduled sampling训练/推断讨论。BOS移位、EOS损失、补齐不变、词元/句子加权、未来目标不泄漏及全部BPTT导数已核。前向相同而嵌入梯度差0.018125说明教师强制不要求截断隐藏状态。似然恒等与生成行为保留各自条件。'}], 'exposure-bias': [{'en': 'Single AI author checked six paired equations and four explained exercises against Bengio sampling, Huszar v1 two-symbol critique and scoped He v10 open-ended generation findings. Independent Markov-path and replacement-coin enumeration verify accumulation/recovery/periodic boundaries and fixed-fair-first-marginal sampled-prefix counterexample. Current deviation is not historical error occurrence; sampled-prefix r is opposite the source truth probability. Undefined ratios, gold NLL and label dependence checked. No argmax theorem, universal error law or real-model replication claimed.', 'zh': '单AI作者核六组公式和四解释习题，依据Bengio采样、Huszar v1两符号批评及限定He v10开放式生成发现。独立Markov路径与替换硬币枚举核累积/恢复/周期边界，以及固定公平首词边缘的采样前缀反例。当前偏离不等于历史错误，模型前缀r与来源真实概率互补。无定义比值、真实NLL及标签依赖已检；不宣称argmax定理、普遍错误规律或真实模型复现。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-011c.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==77
    browser=json.loads((PENDING/'figures-011c/browser-final.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011c/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011c'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']==('engineering' if topic=='machine-translation' else 'concept') and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-12',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(module.demo());new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/nlp'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-12','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. The four-topic group passed eight numeric/encoding checks and24 isolated language/width cases with four fallback fonts; eight actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；本组八项数值/编码检查、24组语言/宽度及四字体检查通过，AI作者实际查看八张截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen={}
    for meta in metadata.values():
        for s in meta['sources']:
            if s['id'] in seen:
                assert seen[s['id']]==s,('Conflicting shared source',s['id'])
                continue
            assert not re.search(r"['\"]"+re.escape(s['id'])+r"['\"]",original),s['id']
            seen[s['id']]=s;values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==6
    changed[source_path]=prepend(original,'const rows: Row[] = [',rows).encode()
    quiz=ROOT/'src/data/checks.ts';changed[quiz]=prepend(quiz.read_text(),'export const checks: Record<string, KnowledgeCheck> = {',
        [json.dumps(t)+': '+json.dumps(m['quiz'],ensure_ascii=False)+',' for t,m in metadata.items()]).encode()
    relationships=ROOT/'src/data/relationships.ts';original=relationships.read_text()
    text=prepend(original,'export const prerequisites: Record<string, string[]> = {',
        [json.dumps(t)+': '+json.dumps(m['prerequisites'])+',' for t,m in metadata.items()])
    pairs=[];seen=set()
    for topic,meta in metadata.items():
        for other in meta['related']:
            key=tuple(sorted((topic,other)))
            if key not in seen and json.dumps([topic,other]) not in original and json.dumps([other,topic]) not in original:
                pairs.append(json.dumps([topic,other])+',');seen.add(key)
    changed[relationships]=prepend(text,'export const relatedPairs: [string, string][] = [',pairs).encode()
    for path in new:assert not path.exists(),('Refusing overwrite',path)
    return new,changed

def stage_at(stage,new,changed):
    assert not stage.exists(),'A fresh stage directory is required'
    stage.mkdir(parents=True)
    shutil.copytree(ROOT/'src',stage/'src')
    shutil.copytree(ROOT/'docs/batches',stage/'docs/batches')
    (stage/'public').symlink_to(ROOT/'public',target_is_directory=True)
    (stage/'node_modules').symlink_to(ROOT/'node_modules',target_is_directory=True)
    shutil.copyfile(ROOT/'package.json',stage/'package.json')
    (stage/'scripts').mkdir();(stage/'tests').mkdir()
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-sequence-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_sequence_figures.py',ROOT/'tests/test_sequence_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    for path,data in (new|changed).items():
        out=stage/path.relative_to(ROOT);out.parent.mkdir(parents=True,exist_ok=True)
        assert not out.is_symlink(),('Refusing to mutate linked input',out)
        with out.open('wb' if path in changed else 'xb') as f:f.write(data)
    print(f'Staged candidate at {stage}; no production or frozen repository files changed.')

def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--stage',type=Path);group.add_argument('--apply',action='store_true');args=parser.parse_args()
    new,changed=prepare()
    if args.stage:stage_at(args.stage.resolve(),new,changed)
    elif args.apply:
        acceptance=json.loads((PENDING/'stage-validation-011c.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==85
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and six deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
