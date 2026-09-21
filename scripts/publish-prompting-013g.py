"""One-time 013g registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all four teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('in-context-learning', 'prompt-engineering', 'few-shot-prompting', 'structured-output')
METHODS={'in-context-learning': 'Single AI author. Viewed PDF3/4 sections2/3: function-task sampling, prefix loss, from-scratch numerical Transformer training and least-squares baseline. No neural model reproduced. New scoped reading: viewed PDF6/7 section2 and Figure2.1, read PDF3 Figure1.1 text. No task-specific gradient update; existing Source object preserved. 7 paired equations and four explained exercises. Finite15-task posterior, ambiguity, repeated noiseless examples, identification, squared-risk identity and likelihood ratios checked. No Transformer mechanism or neural reproduction claim.', 'prompt-engineering': 'Single AI author. Viewed PDF2/3 sections3.1/3.2 and Table1 caption: a limited translation example, prompt formatting and API/model-size uncertainty. Findings are not universal prompt rules. Viewed PDF5 section5 and footnotes: content-free inputs, diagonal probability scaling, softmax versus argmax, and distinction from confidence calibration. Do not implement the suspect zero-W generation footnote. 6 paired equations and four explained exercises. Exact binomial order statistics checked by exhaustive small enumerations and independent seeded test simulation. Split IDs, abstention denominators and serialized input checked; input quoting is not a security guarantee.', 'few-shot-prompting': 'Single AI author. New scoped reading: viewed PDF6/7 section2 and Figure2.1, read PDF3 Figure1.1 text. No task-specific gradient update; existing Source object preserved. Viewed PDF3/4:26 datasets,16 default demonstrations, reduced six-dataset evaluation for largest models, gold/random labels and ablations. Not a claim that labels never matter. Viewed PDF5 section5 and footnotes: content-free inputs, diagonal probability scaling, softmax versus argmax, and distinction from confidence calibration. Do not implement the suspect zero-W generation footnote. 7 paired equations and four explained exercises. All24 orders, prior and recency counts, ratio/softmax rank versus probability distinction, wrong labels and incomplete class evidence checked. Empirical paper scope preserved.', 'structured-output': 'Single AI author. Read PDF3–6 text and viewed PDF7 section5:9558 schemas in Table1, efficiency on common covered instances, declared/empirical/true coverage, single greedy run and format-enabled validation. No benchmark replicated. New scoped reading: sections4–6 relevant HTML text, duplicate-name SHOULD and interoperability behavior, arrays and numeric grammar opening; existing Source object preserved. Read sections6.1.1/6.1.2,6.5.3,7.2.1/7.2.2: numeric integer semantics, enum, required and format vocabularies. HTML text only. Read section10.3.2.3: additionalProperties and its same-schema dependencies; no complete validator implementation claimed. 4 paired equations and four explained exercises. Four layer counts11/6/5/2, numeric integer versus boolean, exact long decimals, duplicate/nonfinite/huge exponent/depth/size rejection and bounded retries checked. One authored contract, not a general JSON Schema engine.'}
CHECKS={'in-context-learning': [{'en': 'Finite15-task posterior, ambiguity, repeated noiseless examples, identification, squared-risk identity and likelihood ratios checked. No Transformer mechanism or neural reproduction claim.', 'zh': '核15任务后验、歧义、重复无噪声例、识别、平方风险分解和似然比；不冒充Transformer机制或神经复现。'}], 'prompt-engineering': [{'en': 'Exact binomial order statistics checked by exhaustive small enumerations and independent seeded test simulation. Split IDs, abstention denominators and serialized input checked; input quoting is not a security guarantee.', 'zh': '精确二项最大值与小规模穷举和固定种子独立测试对照；核划分ID、弃答分母、串行化输入，不将引号当安全保证。'}], 'few-shot-prompting': [{'en': 'All24 orders, prior and recency counts, ratio/softmax rank versus probability distinction, wrong labels and incomplete class evidence checked. Empirical paper scope preserved.', 'zh': '核全部24排列、先验近因计数、比值与softmax排名相同但概率不同、错标签和缺类证据；保留论文实证范围。'}], 'structured-output': [{'en': 'Four layer counts11/6/5/2, numeric integer versus boolean, exact long decimals, duplicate/nonfinite/huge exponent/depth/size rejection and bounded retries checked. One authored contract, not a general JSON Schema engine.', 'zh': '核四层11/6/5/2、整数值与布尔、长小数精确运算、重复/非有限/巨指数/深度/大小拒绝及重试预算；单合同非通用schema引擎。'}]}
SOURCE_LOCATORS={'in-context-learning': {'brown-gpt3-2020-v4': 'New scoped reading: viewed PDF6/7 section2 and Figure2.1, read PDF3 Figure1.1 text. No task-specific gradient update; existing Source object preserved.'}, 'prompt-engineering': {}, 'few-shot-prompting': {'brown-gpt3-2020-v4': 'New scoped reading: viewed PDF6/7 section2 and Figure2.1, read PDF3 Figure1.1 text. No task-specific gradient update; existing Source object preserved.'}, 'structured-output': {'rfc8259-json': 'New scoped reading: sections4–6 relevant HTML text, duplicate-name SHOULD and interoperability behavior, arrays and numeric grammar opening; existing Source object preserved.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013g-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figure-evidence-013g/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013g/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013g'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind'] in ('concept','engineering') and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;9 numeric/geometry tests and24 responsive cases passed. Eight selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，9数值/几何与24响应式组合通过；实看8张最终图，完整页面验收另记。'}],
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
    assert len(rows)==7 and len(seen)==9 and reused=={'brown-gpt3-2020-v4','rfc8259-json'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-prompting-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_prompting_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_prompting_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013g.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==61
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and seven new sources; two existing objects reused; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
