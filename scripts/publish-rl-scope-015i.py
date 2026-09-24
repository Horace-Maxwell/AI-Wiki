"""One-time 015i registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all three teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('hierarchical-rl','safe-rl','rl-evaluation')
METHODS={'hierarchical-rl': 'Single AI author. Scoped reading: Artificial Intelligence112:181–211;31-page journal copy hosted by UMass. Read6/7/9/10/11 and viewed9: initiation/arrival termination, multi-time models and option value iteration. K is a discounted exit kernel, not ordinary probability. Author old site returned502; not a complete proof/experimental audit. v2 dated2016-12-03,9 pages; read2–3 and850 identity characters on page1. Call-and-return, arrival value, intra-option/termination gradients and initiation-everywhere assumption. No full appendix or training reproduction; preprint date is not a conference date. Seven paired equations and four explained exercises. Initiation, termination after at least one step and discounted exit kernels checked by geometric duration and primitive Bellman identities. All24 sampled models retain signed prediction errors; model construction and decision counts separated. Restricted options lose value. Not an Option-Critic training reproduction.', 'safe-rl': 'Single AI author. Scoped reading: PMLR70:22–31,10 pages; read2/5/6 and viewed5. Expected-cost CMDPs, distinction between conservative theoretical and practical approximate updates, Equations10–16, line search/recovery/cost upper bounds. No neural training or full-proof reproduction, and no pathwise-safety claim for sampled implementations. JMLR16:1437–1480,44 pages, published August2015 per first page. Read1/5 in full: objective versus exploration, worst-case/risk-sensitive/constrained criteria and training/deployment distinction. Other algorithms located only; no full-survey audit. Seven paired equations and four explained exercises. Exact two-stage policy mixtures checked against budget vertices and analytic frontier. All8 empirical models retain five true budget failures. Expected cost does not imply pathwise safety; dual average and last policy differ. Original finite model, not CPO or a deployment safety certificate.', 'rl-evaluation': 'Single AI author. Scoped reading: Read5–8 and1450 identity characters of the17-page conference PDF; viewed7. Protocols, stratified bootstrap, small-sample coverage, profiles, IQM and gap. Visually checked prose1/N versus Equation1’s1/M; task averaging follows1/M. No full appendix or benchmark reproduction; pointwise bands are not simultaneous coverage. Fixed2024-08-12 commit. Read all95 metric lines, library70–122/171–206/211–300, README14–42; only first14 license lines for Apache identity. Floor trimming, half-tie improvement, strict profiles and independent within-task resampling; global np.random behavior is not certified by a parameter description. No copying/execution. Seven paired equations and four explained exercises. Synthetic six-task data, four training units and ten episodes per unit clearly separated. Floor-trim IQM, task-mean median, half-ties and strict profiles checked independently. All8 seed intervals retained; fixed-task independent-column bootstrap does not establish population or small-sample coverage. No upstream execution or actual RL training.'}
CHECKS={'hierarchical-rl': [{'en': 'Initiation, termination after at least one step and discounted exit kernels checked by geometric duration and primitive Bellman identities. All24 sampled models retain signed prediction errors; model construction and decision counts separated. Restricted options lose value. Not an Option-Critic training reproduction.', 'zh': '起始集、至少一步后终止和折扣退出核用几何持续时间与原始Bellman等式核验。全部24采样模型保留正负预测误差，建模成本与决策数分开；受限选项损失价值，不冒称Option-Critic训练复现。'}], 'safe-rl': [{'en': 'Exact two-stage policy mixtures checked against budget vertices and analytic frontier. All8 empirical models retain five true budget failures. Expected cost does not imply pathwise safety; dual average and last policy differ. Original finite model, not CPO or a deployment safety certificate.', 'zh': '精确两阶段策略混合以预算顶点和解析前沿核验。八个经验模型的五次真实超支保留；期望成本不保证逐轨迹安全，双重更新平均与末轮不同。原创有限模型，不冒称CPO或部署安全证书。'}], 'rl-evaluation': [{'en': 'Synthetic six-task data, four training units and ten episodes per unit clearly separated. Floor-trim IQM, task-mean median, half-ties and strict profiles checked independently. All8 seed intervals retained; fixed-task independent-column bootstrap does not establish population or small-sample coverage. No upstream execution or actual RL training.', 'zh': '合成六任务数据、四训练单位和各十回合明确区分。向下取整截尾IQM、任务均值中位数、半权平局与严格profile独立核验；八种子区间保留，固定任务独立列bootstrap不证明总体或小样本覆盖。未执行上游代码或实际RL训练。'}]}
SOURCE_LOCATORS={}
def compact(result):
 result={k:v for k,v in result.items() if k not in ('episode_returns','bootstrap_draws','raw_scores')}
 if 'dual' in result:result['dual']={k:v for k,v in result['dual'].items() if k!='trace'}
 return result
def figure_default(topic,data):
 row=next(x for x in data['result']['runs'] if x['seed']==0 and (topic!='hierarchical-rl' or x['samples_per_option_start']==32))
 return compact(row)
def demo_output(module):return compact(module.experiment())

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015i-integrated.json').read_text())
    assert evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==40
    browser=json.loads((PENDING/'figure-evidence-015i/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015i/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015i'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;10 numeric/geometry tests and18 current responsive cases passed. All nine selected current captures directly viewed; no figure failure or post-capture asset edit in this group. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，10数值/几何与18个当前响应式组合通过；九张当前选定图均直接实看，本组没有图形失败或捕获后资产修改，资产与稿件SHA绑定，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-rl-scope-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_rl_scope_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_rl_scope_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/rl_scope_article_support.py',stage/'tests/rl_scope_article_support.py')
    shutil.copyfile(ROOT/'tests/test_rl_scope_math_ml_articles.py',stage/'tests/test_rl_scope_math_ml_articles.py')
    for name in ['checkpoint-015i-drafts.json','manuscripts-015i-review/all-seeds.json']+[f'program-templates-015i/{t}.py' for t in TOPICS]:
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
        acceptance=json.loads((PENDING/'stage-validation-015i.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==58
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered three topics and six new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
