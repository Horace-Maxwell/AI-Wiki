"""One-time 011l registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('text-to-speech','vocoder','wavenet','tacotron')
METHODS={'text-to-speech': 'Single AI author checked Flite component/context boundaries and FastSpeech duration/focus assumptions; original log1p linear regression, zero-duration and half-up behavior. Six paired equations, four explained exercises and nine-unit actual training. The program is a narrow front end and timing model, not full speech synthesis.', 'vocoder': 'Single AI author checked source-filter pitch/resonance distinctions, exact least-squares squared-window inverse, original no-momentum Griffin-Lim projection argument and phase ambiguity. Seven paired equations and four explained exercises; circular synthetic signals and stable resonators, no listening benchmark.', 'wavenet': 'Single AI author checked the fixed 2016 architecture, companding versus explicit 16-grid encoding, actual quantized hidden input, strict shift, dilations, gates/residual/skip gradients and serial sampling cost. Eight paired equations, four explained exercises, all49 scalar gradients and actual synthetic training; not full conditioned WaveNet.', 'tacotron': 'Single AI author checked original Tacotron grouped last-frame feedback, paired L1 and zero padding against fixed Tacotron2 attention/gate/MSE differences. Seven paired equations, four explained exercises, full toy attention/output/postprojection gradients. Fixed memory/query are not CBHG/GRUs; no speech corpus or listening claim.'}
CHECKS={'text-to-speech': [{'en': 'Normalization/cardinal versus digit reading, supplied homograph sense, declared lexicon scope, log1p gradient and frame expansion verified. Focus1 reverse path retains counts but has three backward moves;25 versus12 rounded frames and deletion0 tested.', 'zh': '核验基数/逐位规范化、外部同形词选择、小词典范围、log1p梯度和时长展开；focus为1的倒序路径计数相同但后退3次，25/12帧与删除0帧均实测。'}], 'vocoder': [{'en': 'Independent real analysis-matrix least-squares solve, projection idempotence/orthogonality, window coverage, silence and invalid boundaries tested. Forty-step magnitude loss0.404261 to0.00130450 does not recover original samples; sign ambiguity and seeds checked.', 'zh': '独立实分析矩阵最小二乘、投影幂等/正交、窗覆盖、静音和边界均验证；40步幅度损失0.404261降至0.00130450不表示恢复原样本，变号歧义和种子均核验。'}], 'wavenet': [{'en': 'All49 parameter finite differences, uniform log16 baseline, exact-zero code8 and compressed grid1/15 tested. Input50 changes only logits51–58;250-step NLL2.763944 to1.095498 and seeded ancestral samples computed. Removed unused last residual gain without changing outputs.', 'zh': '全部49参数差分、log16均匀基线、零映射代码8及压扩网格1/15均验证；输入50只改变logit51—58，250步NLL2.763944降至1.095498并实际采样。去除闲置末层残差增益，输出不变。'}], 'tacotron': [{'en': 'Actual attention/W/P gradients, L1 zero subgradient, seven-to-eight padding, teacher frames2/4/6 versus predicted group ends and whole-sequence postprocessing tested.200-step loss0.753724 to0.361774; external step limit is not a learned gate.', 'zh': '实际attention/W/P梯度、L1零次梯度、七补八帧、真实2/4/6帧与预测组末帧、全序列后处理均验证；200步损失0.753724降至0.361774，外部步数限制不冒充学习式门。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-011l-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==102
    browser=json.loads((PENDING/'figure-evidence-011l/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011l/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011l'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-13',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        snapshot=json.loads((ROOT/'public/examples/audio'/topic/'data.json').read_text())
        from math import isclose
        def same(a,b):
            if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(same(v,b[k]) for k,v in a.items())
            if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
            if isinstance(a,float):return isinstance(b,(int,float)) and isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
            return a==b
        assert snapshot['programSHA256']==sha(code.encode()) and same(module.demo(),snapshot['result'])
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(snapshot['result']);new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/audio'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-13','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. The four-topic group passed14 numeric/encoding checks and24 isolated language/width cases with four fallback fonts; eight representative actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；本组14项数值/编码检查、24组语言/宽度及四字体检查通过，AI作者实际查看八张代表截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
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
    assert len(rows)==12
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-tts-vocoders-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_tts_vocoder_figures.py',ROOT/'tests/test_tts_vocoders_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011l.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==110
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and twelve deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
