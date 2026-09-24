"""One-time 015h registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; both teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('imitation-learning','inverse-rl')
METHODS={'imitation-learning': 'Single AI author. Scoped reading: Read physical pages2–4 of the official9-page PDF: expert/learner state distributions, conditions on quadratic and uT error bounds, mixed execution/expert labels/aggregation and validation selection. Later proofs and experiments not fully read; an existence guarantee is not a guarantee for any final iterate. Fixed2025-01-07 commit. Read122-line README,21-line MIT license, bc40–155, dagger210–291/425–459, mce_irl38–144/467–498. Execution versus expert labels and causal entropy distinguished. Reference only, no copying/execution or blanket verification of branches/terminal/discount conventions. 6 paired equations and four explained exercises. Expert/learner distributions, the conditional cost bounds, execution versus labels and equal-budget comparisons checked. Closed-form and exhaustive actuator calculations verify exact cost; evaluation replacement cannot alter fitting. All8seeds retain two final-iterate failures, and 416-per-arm/shared32/total800 queries are distinct. Not a neural BC or universal DAgger guarantee.', 'inverse-rl': 'Single AI author. Scoped reading: ICML2000 author archive,8 pages. Text extraction is corrupted by font encoding; read rendered pages1–3. Known finite MDP, complete deterministic policy, state-only rewards, Equation4 for0<gamma<1 and zero/constant ambiguities. Remaining5 pages unread; no LP reproduction. Author landing page identifies AAAI2008 and an off-by-one correction; linked6-page copy has a2010 copyright line but no stated correction date. Read2–3 and viewed3. Finite deterministic paths, feature gradients and stochastic approximation; independently checked concave log-likelihood/convex NLL rather than copying page3 wording. No infinite-path convergence or later experimental audit. Fixed2025-01-07 commit. Read122-line README,21-line MIT license, bc40–155, dagger210–291/425–459, mce_irl38–144/467–498. Execution versus expert labels and causal entropy distinguished. Reference only, no copying/execution or blanket verification of branches/terminal/discount conventions. 8 paired equations and four explained exercises. Known-policy constraints, finite deterministic MaxEnt gradients/covariance Hessian, fixed constant/temperature and terminal shaping conditions independently checked. Enumeration agrees with backward planning; stochastic reweighting does not invent control. All8seeds retain three changed-map failures. True reward is absent from fitting, and author-copy convexity wording is corrected by derivation.'}
CHECKS={'imitation-learning': [{'en': 'Expert/learner distributions, the conditional cost bounds, execution versus labels and equal-budget comparisons checked. Closed-form and exhaustive actuator calculations verify exact cost; evaluation replacement cannot alter fitting. All8seeds retain two final-iterate failures, and 416-per-arm/shared32/total800 queries are distinct. Not a neural BC or universal DAgger guarantee.', 'zh': '专家/学习者分布、条件性成本界、执行与标签及同预算比较逐项核；封闭式和噪声枚举核精确成本，替换评价不改拟合。八种子保留末轮两失败，416每臂/32共享/800总查询分开，不冒称神经BC或普适DAgger保证。'}], 'inverse-rl': [{'en': 'Known-policy constraints, finite deterministic MaxEnt gradients/covariance Hessian, fixed constant/temperature and terminal shaping conditions independently checked. Enumeration agrees with backward planning; stochastic reweighting does not invent control. All8seeds retain three changed-map failures. True reward is absent from fitting, and author-copy convexity wording is corrected by derivation.', 'zh': '已知策略约束、有限确定MaxEnt梯度/协方差Hessian、常数/温度及末端势条件独立核；枚举与反向规划一致，随机重权不赋予不存在的控制。八种子保留三迁移失败，真实奖励不入拟合，作者稿凸性措辞以独立推导校正。'}]}
SOURCE_LOCATORS={}
def compact(result):
 return {k:v for k,v in result.items() if k not in ('initial_trace','traces','initial_counts')}
def figure_default(topic,data):return compact(data['result']['runs'][0])
def demo_output(module):return compact(module.experiment())

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015h-integrated.json').read_text())
    assert evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==31
    browser=json.loads((PENDING/'figure-evidence-015h/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==12 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015h/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015h'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind'] in ('concept','engineering') and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-24',reviewMethod=METHODS[topic],reviewRecord=topic)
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
            if isinstance(a,(list,tuple)):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
            if isinstance(a,float):return isinstance(b,(int,float)) and isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
            return a==b
        assert snapshot['programSHA256']==sha(code.encode()) and same(demo_output(module),figure_default(topic,snapshot))
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(demo_output(module));new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/generative'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-24','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;9 numeric/geometry tests and12 current responsive cases passed. All six selected current captures directly viewed after correcting the retained initial transfer color-domain failure. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，9数值/几何与12个当前响应式组合通过；六张当前选定图均直接实看，初次数值色标越界已修正并保留失败资产，资产与稿件SHA绑定，完整页面验收另记。'}],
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
    assert len(rows)==4 and len(seen)==4 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-imitation-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_imitation_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_imitation_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/imitation_article_support.py',stage/'tests/imitation_article_support.py')
    shutil.copyfile(ROOT/'tests/test_imitation_math_ml_articles.py',stage/'tests/test_imitation_math_ml_articles.py')
    for name in ['checkpoint-015h-drafts-complete.json','manuscripts-015h-initial/all-seeds.json']+[f'program-templates-015h/{t}.py' for t in TOPICS]:
        out=stage/'editorial/pending-015'/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(PENDING/name,out)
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
        acceptance=json.loads((PENDING/'stage-validation-015h.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==43
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered two topics and four new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
