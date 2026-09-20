"""One-time 013d registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('instruction-tuning', 'supervised-finetuning', 'lora', 'qlora', 'adapters', 'prompt-tuning')
METHODS={'instruction-tuning': 'Single AI author read FLAN v1 PDF3/4 and section2 opening; T0 v1 PDF4/5 task taxonomy/templates. Seven paired equations and four explained exercises. Original lexical bit-task classifier, exact input-only ceiling, template feature equality, unknown words/XOR, all coefficient finite differences. Explicit hand-designed features, not a pretrained model or universal unseen-task result.', 'supervised-finetuning': 'Single AI author additionally viewed InstructGPT v1 PDF6 sections3.1/3.2 and read selected subsequent text; Li/Liang ACL2021 PDF4/5 conditional likelihood and prefix method. Seven paired equations and four explained exercises. Original shifted response-mask bigram training, EOS, token/example weights, all25 derivatives and analytic.5/.6 optima. Prompt loss mask not input deletion; no packing/padding or full-model training.', 'lora': 'Single AI author read LoRA v2 PDF4/5 sections4.1/4.2 and Houlsby ICML2019 PDF2/3. Seven paired equations and four explained exercises. Actual factor optimization, all gradients including scale.7, frozen base, merge equality on new inputs, zero-factor failure and known SVD tail losses. Identity-design squared-loss oracle only; no unconditional latency or rank guarantee.', 'qlora': 'Single AI author read QLoRA v1 PDF4/5 section3 and AppendixE16 numerical code values; LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original NF4 nibble packing, nearest-code oracle, zero/odd blocks, frozen-code factor training, SVD bound and all factor gradients. Uniform integer scale proxy explicitly not FP8; float64 teaching, no BF16/paging/GPU benchmark.', 'adapters': 'Single AI author viewed Houlsby ICML2019 PDF2/3 Figure2 and sections2/2.1, plus LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original trained tanh residual, all parameter/input derivatives, exact initial identity, affine least-squares baseline,49-point grid and nonaffinity counterexample. Distinguishes module/internal skip from outer residual and additional LayerNorm/head; no BERT replication.', 'prompt-tuning': 'Single AI author viewed Lester EMNLP2021 PDF2/3 sections2/2.1 and Li/Liang ACL2021 PDF4/5 sections3.3/4.1–4.3. Seven paired equations and four explained exercises. Actual prompt training through fixed attention, all six finite-difference gradients, key/value paths, frozen33 weights, positions and zero-prompt checks. Teacher soft labels on random3D model, no T5 or language-transfer claim.'}
CHECKS={'instruction-tuning': [{'en': 'Single AI author read FLAN v1 PDF3/4 and section2 opening; T0 v1 PDF4/5 task taxonomy/templates. Seven paired equations and four explained exercises. Original lexical bit-task classifier, exact input-only ceiling, template feature equality, unknown words/XOR, all coefficient finite differences. Explicit hand-designed features, not a pretrained model or universal unseen-task result.', 'zh': '核指令条件、模板与任务留出、已知词特征捷径和.75无指令上限；不冒充LLM泛化。'}], 'supervised-finetuning': [{'en': 'Single AI author additionally viewed InstructGPT v1 PDF6 sections3.1/3.2 and read selected subsequent text; Li/Liang ACL2021 PDF4/5 conditional likelihood and prefix method. Seven paired equations and four explained exercises. Original shifted response-mask bigram training, EOS, token/example weights, all25 derivatives and analytic.5/.6 optima. Prompt loss mask not input deletion; no packing/padding or full-model training.', 'zh': '核目标移位、回答掩码含EOS、词元/样本权重、25梯度和.5/.6极限；提示仍作条件。'}], 'lora': [{'en': 'Single AI author read LoRA v2 PDF4/5 sections4.1/4.2 and Houlsby ICML2019 PDF2/3. Seven paired equations and four explained exercises. Actual factor optimization, all gradients including scale.7, frozen base, merge equality on new inputs, zero-factor failure and known SVD tail losses. Identity-design squared-loss oracle only; no unconditional latency or rank guarantee.', 'zh': '核增量秩、随机A/零B、双零停滞、尺度梯度、冻结与合并、SVD界的单位设计假设。'}], 'qlora': [{'en': 'Single AI author read QLoRA v1 PDF4/5 section3 and AppendixE16 numerical code values; LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original NF4 nibble packing, nearest-code oracle, zero/odd blocks, frozen-code factor training, SVD bound and all factor gradients. Uniform integer scale proxy explicitly not FP8; float64 teaching, no BF16/paging/GPU benchmark.', 'zh': '核NF4事实数值、真实半字节打包、尺度与全零/奇数边界、冻结因子训练；代理不是FP8，理论位数不是内存实测。'}], 'adapters': [{'en': 'Single AI author viewed Houlsby ICML2019 PDF2/3 Figure2 and sections2/2.1, plus LoRA v2 PDF4/5. Seven paired equations and four explained exercises. Original trained tanh residual, all parameter/input derivatives, exact initial identity, affine least-squares baseline,49-point grid and nonaffinity counterexample. Distinguishes module/internal skip from outer residual and additional LayerNorm/head; no BERT replication.', 'zh': '核内外残差、tanh梯度/Jacobian、仿射基线、49点网格与非仿射反例；另训归一化/任务头条件明确。'}], 'prompt-tuning': [{'en': 'Single AI author viewed Lester EMNLP2021 PDF2/3 sections2/2.1 and Li/Liang ACL2021 PDF4/5 sections3.3/4.1–4.3. Seven paired equations and four explained exercises. Actual prompt training through fixed attention, all six finite-difference gradients, key/value paths, frozen33 weights, positions and zero-prompt checks. Teacher soft labels on random3D model, no T5 or language-transfer claim.', 'zh': '核输入提示与各层前缀、固定query的单层假设、键值双路径梯度、33冻结权重及6提示参数；合成教师非自然语言迁移。'}]}
SOURCE_LOCATORS={'supervised-finetuning': {'ouyang-instructgpt-2022-v1': 'Existing Source/access date preserved; additionally viewed PDF6 sections3.1/3.2 demonstration/RM/PPO and user-based split/deduplication, plus selected text310–390. No model reproduction.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013d-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==77
    browser=json.loads((PENDING/'figure-evidence-013d/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013d/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013d'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-20',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        snapshot=json.loads((ROOT/'public/examples/generative'/topic/'data.json').read_text())
        from math import isclose
        def same(a,b):
            if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(same(v,b[k]) for k,v in a.items())
            if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
            if isinstance(a,float):return isinstance(b,(int,float)) and isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
            return a==b
        assert snapshot['programSHA256']==sha(code.encode()) and same(json.loads(json.dumps(module.demo(),allow_nan=False)),snapshot['result'])
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(snapshot['result']);new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/generative'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-20','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;11 numeric/geometry tests and36 responsive cases passed. Twelve selected captures checked:seven final directly viewed,five byte-identical to previously viewed images. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，11数值/几何与36响应式组合通过；核查12张图：7张最终图实看、5张与已看图SHA相同，完整页面验收另记。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen={}
    existing={x['id']:x for x in json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=ROOT,text=True))}
    reused=set()
    for meta in metadata.values():
        for s in meta['sources']:
            if s['id'] in seen:
                assert seen[s['id']]==s,('Conflicting shared source',s['id'])
                continue
            seen[s['id']]=s
            if s['id'] in existing:
                assert existing[s['id']]==s,('Existing source differs',s['id'])
                reused.add(s['id']);continue
            values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==7 and len(seen)==8 and reused=={'ouyang-instructgpt-2022-v1'}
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
    # Reject existing literal prerequisite entries before generating duplicate keys.
    for topic in TOPICS:
        assert not re.search(r'^\s*(?:'+re.escape(topic)+r'|[\"\']'+re.escape(topic)+r'[\"\'])\s*:', original, re.M), ('Existing relationship requires an explicit merge',topic)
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
    shutil.copyfile(ROOT/'requirements-examples.txt',stage/'requirements-examples.txt')
    (stage/'scripts').mkdir();(stage/'tests').mkdir()
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_finetuning_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_finetuning_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013d.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==89
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and seven new sources; one exact existing object reused; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
