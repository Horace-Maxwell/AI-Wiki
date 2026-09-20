"""One-time 012j registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; the official pinned SentencePiece package is used.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('tokenizer-bpe', 'sentencepiece', 'tokenizer-unigram', 'scaling-laws')
METHODS={'tokenizer-bpe': 'Single AI author checked Sennrich section 3.2/Algorithm 1, Kudo section 3.1 and fixed subword-nmt encode lines 276–338. Six paired equations and four explained exercises; weighted counts, overlap counterexample, ranked application, exhaustive covered-alphabet roundtrips and character versus byte coverage. Original code uses the paper four-word fixture; no translation replication.', 'sentencepiece': 'Single AI author checked SentencePiece sections 2 and 3.1–3.5, fixed normalization docs/proto options and versioned Python API. Six paired equations and four explained exercises; actual official 0.2.1 library trains three tiny models, verifies normalized versus raw recovery, model-local IDs, unknown characters and serialized reload. No all-Unicode reversibility or throughput claim; local macOS execution only.', 'tokenizer-unigram': 'Single AI author checked Kudo sections 3.1–3.4/equations 6–7 and the SentencePiece pipeline. Seven paired equations and four explained exercises; independent exhaustive paths check marginal, Viterbi and expected counts; fixed-vocabulary EM hand update and monotonicity; tempered sampling. No EOS/length model, full vocabulary pruning or NMT reproduction.', 'scaling-laws': 'Single AI author checked Kaplan v1 Figure 1/Table 1/sections 2.2–3.2 and Hoffmann v1 sections 2–3.3/equations 2–3. Seven paired equations and four explained exercises; synthetic floor fit, normal equations, parameter-unit conversion, withheld sizes, regime change and deletion sensitivity. Zero-floor comparison changes objective as well as floor. No LLM training, universal exponent or confidence-interval claim.'}
CHECKS={'tokenizer-bpe': [{'en': 'Single AI author checked Sennrich section 3.2/Algorithm 1, Kudo section 3.1 and fixed subword-nmt encode lines 276–338. Six paired equations and four explained exercises; weighted counts, overlap counterexample, ranked application, exhaustive covered-alphabet roundtrips and character versus byte coverage. Original code uses the paper four-word fixture; no translation replication.', 'zh': '核词频加权、aaa重叠计数与替换差异、rank顺序、词界版本和已覆盖字符穷举往返；代码原创，四词fixture注明论文出处，未复现翻译。'}], 'sentencepiece': [{'en': 'Single AI author checked SentencePiece sections 2 and 3.1–3.5, fixed normalization docs/proto options and versioned Python API. Six paired equations and four explained exercises; actual official 0.2.1 library trains three tiny models, verifies normalized versus raw recovery, model-local IDs, unknown characters and serialized reload. No all-Unicode reversibility or throughput claim; local macOS execution only.', 'zh': '真实0.2.1官方库训练48记录/三模型，核正规化损失、identity与独立空白参数、模型局部ID、未知雪及序列化重载；未声称全部Unicode可逆或吞吐性能。'}], 'tokenizer-unigram': [{'en': 'Single AI author checked Kudo sections 3.1–3.4/equations 6–7 and the SentencePiece pipeline. Seven paired equations and four explained exercises; independent exhaustive paths check marginal, Viterbi and expected counts; fixed-vocabulary EM hand update and monotonicity; tempered sampling. No EOS/length model, full vocabulary pruning or NMT reproduction.', 'zh': '核路径乘积/边缘和/后验、前后向期望计数、单步EM与单调性、指数采样；不把Z当完整全字符串模型，不冒称实现全部词表剪枝。'}], 'scaling-laws': [{'en': 'Single AI author checked Kaplan v1 Figure 1/Table 1/sections 2.2–3.2 and Hoffmann v1 sections 2–3.3/equations 2–3. Seven paired equations and four explained exercises; synthetic floor fit, normal equations, parameter-unit conversion, withheld sizes, regime change and deletion sensitivity. Zero-floor comparison changes objective as well as floor. No LLM training, universal exponent or confidence-interval claim.', 'zh': '核nat/token与参数单位、拟合下限、六点拟合两点留出、改变条件的误差及删点敏感性；对照同时改变目标与下限，不冒称95%区间或真实大模型成绩。'}]}
SOURCE_LOCATORS={'sentencepiece': {'tokens-sentencepiece-emnlp2018': 'Read sections 2 and 3.1–3.4 with PDF2/3 actually viewed; additionally read section 3.5 text lines221–253 on self-contained model vocabulary, compiled normalization and Protocol Buffers. No throughput reproduction.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012j-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figure-evidence-012j/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012j/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012j'/topic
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
            'sourceChecks':[{'source':s['id'],'locator':SOURCE_LOCATORS.get(topic,{}).get(s['id'],s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic; 10 numeric/geometry tests and 24 responsive cases passed. Eight Chinese-mobile/English-desktop figure screenshots actually viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，10数值/几何检查和24响应式组合通过；实看8张中文手机/英文桌面图，完整文章页面验收另记。'}],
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
    assert len(rows)==8 and len(seen)==8 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-tokenization-scaling-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_tokenization_scaling_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_tokenization_scaling_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012j.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==61
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and eight new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
