"""One-time 013c registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all four teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('speculative-decoding', 'sampling-temperature', 'top-k-top-p', 'decoding-constraints')
METHODS={'speculative-decoding': 'Single AI author read Leviathan section2.2 text and PDF3/4 Algorithm1/cost assumptions; Chen v1 PDF3/4 Algorithm2 and scoring qualifications. Eight paired equations and four explained exercises. Original actual block sampler checked by exact enumeration of all27 length-three output probabilities, quarter-grid distributions including zero support and seeded4000 samples. Opposite paper notation reconciled; iid cost curve separate from prefix-varying Markov experiment. No GPU speed or KV rollback implementation.', 'sampling-temperature': 'Single AI author read Holtzman v2 PDF4–6 sections3.1–3.3 and Fan PDF5/6 section5.4. Seven paired equations and four explained exercises. Original finite logits, analytic derivatives versus central differences, shift/rank checks, zero-temperature ties, high-temperature limit and extreme subtraction-overflow correction. Fixed support assumptions and confidence-versus-correctness counterexample. No quality benchmark or learned calibration.', 'top-k-top-p': 'Single AI author read Fan ACL2018 PDF5/6 section5.4 and Holtzman v2 PDF4–6 nucleus definition, renormalization and comparison. Six paired equations and four explained exercises. Original exact-size stable-tie top-k and minimal-prefix top-p, crossing-token, endpoint/full-support checks and actual noncommuting temperature0.5/nucleus0.6 counterexample. One-step TV bound not sequence quality; no generation benchmark.', 'decoding-constraints': 'Single AI author read Hokamp ACL2017 PDF3/4 Algorithm1/Figure3 plus selected3.1/3.2 text, and Post NAACL2018 PDF3/4 sections3–3.3/Figure2. Seven paired equations and four explained exercises. Original AB automaton, all short sequences, six valid length-three probabilities, exact future mass, conditioning products and beam counterexample. Per-state beam uses more slots and is not full GBS/DBA; no universal optimality or performance claim.'}
CHECKS={'speculative-decoding': [{'en': 'Single AI author read Leviathan section2.2 text and PDF3/4 Algorithm1/cost assumptions; Chen v1 PDF3/4 Algorithm2 and scoring qualifications. Eight paired equations and four explained exercises. Original actual block sampler checked by exact enumeration of all27 length-three output probabilities, quarter-grid distributions including zero support and seeded4000 samples. Opposite paper notation reconciled; iid cost curve separate from prefix-varying Markov experiment. No GPU speed or KV rollback implementation.', 'zh': '核接受重叠与正差剩余、零支持、真实分块27输出精确穷举及4000样本；iid成本与前缀变化的Markov实验分开，未实现GPU服务。'}], 'sampling-temperature': [{'en': 'Single AI author read Holtzman v2 PDF4–6 sections3.1–3.3 and Fan PDF5/6 section5.4. Seven paired equations and four explained exercises. Original finite logits, analytic derivatives versus central differences, shift/rank checks, zero-temperature ties, high-temperature limit and extreme subtraction-overflow correction. Fixed support assumptions and confidence-versus-correctness counterexample. No quality benchmark or learned calibration.', 'zh': '核固定有限logit/支持集、熵和概率导数、有限差分、平移/排序、并列极限与极端溢出；错误最高分例区分熵和正确性。'}], 'top-k-top-p': [{'en': 'Single AI author read Fan ACL2018 PDF5/6 section5.4 and Holtzman v2 PDF4–6 nucleus definition, renormalization and comparison. Six paired equations and four explained exercises. Original exact-size stable-tie top-k and minimal-prefix top-p, crossing-token, endpoint/full-support checks and actual noncommuting temperature0.5/nucleus0.6 counterexample. One-step TV bound not sequence quality; no generation benchmark.', 'zh': '核固定大小和平局约定、跨阈值条目、端点1、单步TV及真实.6核顺序反例；不把截断视为事实过滤。'}], 'decoding-constraints': [{'en': 'Single AI author read Hokamp ACL2017 PDF3/4 Algorithm1/Figure3 plus selected3.1/3.2 text, and Post NAACL2018 PDF3/4 sections3–3.3/Figure2. Seven paired equations and four explained exercises. Original AB automaton, all short sequences, six valid length-three probabilities, exact future mass, conditioning products and beam counterexample. Per-state beam uses more slots and is not full GBS/DBA; no universal optimality or performance claim.', 'zh': '核AB连续性自动机、六合法输出总.37、全局束.072与分状态.224、未来质量与条件连乘；计算预算不同，不冒充GBS/DBA。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013c-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figure-evidence-013c/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013c/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013c'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;9 numeric/geometry tests and24 responsive cases passed. Eight final Chinese-mobile/English-desktop screenshots actually inspected. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，9数值/几何与24响应式组合通过；实看8张最终中文手机/英文桌面图，完整页面验收另记。'}],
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
    assert len(rows)==6 and len(seen)==6 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-decoding-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_decoding_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_decoding_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013c.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==61
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and six new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
