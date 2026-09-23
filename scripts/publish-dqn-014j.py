"""One-time 014j registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all three teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('dqn', 'experience-replay', 'target-networks')
METHODS={'dqn': 'Single AI author. Scoped reading: Read PDF1 identity/abstract,3–5,6 opening architecture/training paragraphs; viewed3/5. Explicit2013-12-19v1, not2015 Nature algorithm. No score-table audit or Atari reproduction. Derive loss gradient independently: printed target-minus-Q expression is an update direction, not the stated square-loss gradient. Read PDF1 identity/abstract,6 left-column Methods and right-column evaluation,7; viewed7. Separate target network, uniform replay and stated training conditions only; score/extended tables not audited. Printed variance decomposition and gradient sign require independent correction; no general convergence claim or benchmark replication. Read full2023-10-27 article on API motivation, alternatives and theory. Terminal versus collection truncation and time-remaining state for finite-horizon tasks. No current installation or third-party tutorial audit performed. 7 paired equations and four explained exercises. Checked nonlinear two-hidden-layer network, all106 parameter finite differences, selected-action half-squared loss, terminal masking and actual next observation, four-state backward oracle and gradient-clock target copies. Eight fixed seeds include four early-exit failures; path probability is conditional on fixed action preferences, not an exact diagnosis or Atari reproduction.', 'experience-replay': 'Single AI author. Scoped reading: Read PDF1 identity/abstract,3–5,6 opening architecture/training paragraphs; viewed3/5. Explicit2013-12-19v1, not2015 Nature algorithm. No score-table audit or Atari reproduction. Derive loss gradient independently: printed target-minus-Q expression is an update direction, not the stated square-loss gradient. Read PDF1 identity/abstract,6 left-column Methods and right-column evaluation,7; viewed7. Separate target network, uniform replay and stated training conditions only; score/extended tables not audited. Printed variance decomposition and gradient sign require independent correction; no general convergence claim or benchmark replication. Fixed2020-02-07 commit; read code1–52,145–230,255–280, full readme.md/MIT LICENSE, docs Q-learning-side section. Ring storage, replacement sampling, deepcopy, no_grad and Polyak convention. Old length-based done heuristic not copied. No upstream execution, source reuse or DDPG benchmark audit. Publisher identity/abstract only: May1992, Machine Learning8:293–321, comparison including experience replay. Full-text retrieval failed; this supports historical attribution only, not the exact replay protocol or empirical results. 5 paired equations and four explained exercises. Checked ring capacity, valid size, overwrite/time order, immutable scalar records, with/without-replacement protocols, exhaustive27 triples and cache-mean expectation. Conditional empirical sampling is not fresh independent environment data; Lin1992 reading supports historical attribution at abstract scope only.', 'target-networks': 'Single AI author. Scoped reading: Read PDF1 identity/abstract,6 left-column Methods and right-column evaluation,7; viewed7. Separate target network, uniform replay and stated training conditions only; score/extended tables not audited. Printed variance decomposition and gradient sign require independent correction; no general convergence claim or benchmark replication. Fixed2020-02-07 commit; read code1–52,145–230,255–280, full readme.md/MIT LICENSE, docs Q-learning-side section. Ring storage, replacement sampling, deepcopy, no_grad and Polyak convention. Old length-based done heuristic not copied. No upstream execution, source reuse or DDPG benchmark audit. Read full2023-10-27 article on API motivation, alternatives and theory. Terminal versus collection truncation and time-remaining state for finite-horizon tasks. No current installation or third-party tutorial audit performed. 6 paired equations and four explained exercises. Checked independent parameter storage, online-only semi-gradient, hard-copy after-update clock, tau/rho convention, Fraction-based Polyak recurrence, terminal target and variance identity. Prescribed scalar path is not a learning curve; one fixed-batch descent step is not a convergence proof.'}
CHECKS={'dqn': [{'en': 'Checked nonlinear two-hidden-layer network, all106 parameter finite differences, selected-action half-squared loss, terminal masking and actual next observation, four-state backward oracle and gradient-clock target copies. Eight fixed seeds include four early-exit failures; path probability is conditional on fixed action preferences, not an exact diagnosis or Atari reproduction.', 'zh': '核双隐藏层非线性网络、106参数有限差分、所选动作半平方损失、终止屏蔽与实际下一观测、四状态逆推及梯度步复制。八固定种子保留四次提前退出失败，路径概率以固定动作偏好为条件，不当精确诊断或Atari复现。'}], 'experience-replay': [{'en': 'Checked ring capacity, valid size, overwrite/time order, immutable scalar records, with/without-replacement protocols, exhaustive27 triples and cache-mean expectation. Conditional empirical sampling is not fresh independent environment data; Lin1992 reading supports historical attribution at abstract scope only.', 'zh': '核环形容量、有效大小、覆盖与时间顺序、不可变标量行、有/无放回、穷举27三元组及缓存均值期望。条件经验抽样不当新独立环境数据；Lin1992只在摘要范围支持历史归属。'}], 'target-networks': [{'en': 'Checked independent parameter storage, online-only semi-gradient, hard-copy after-update clock, tau/rho convention, Fraction-based Polyak recurrence, terminal target and variance identity. Prescribed scalar path is not a learning curve; one fixed-batch descent step is not a convergence proof.', 'zh': '核独立参数存储、仅在线半梯度、更新后硬复制时钟、tau/rho约定、分数Polyak递推、终止目标和方差恒等式。规定标量路径不是学习曲线，固定批次一次下降不是收敛证明。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014j-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figure-evidence-014j/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014j/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014j'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind'] in ('concept','engineering') and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-23',reviewMethod=METHODS[topic],reviewRecord=topic)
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
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-23','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;11 numeric/geometry tests and18 responsive cases passed. All six selected current captures directly viewed. Browser inputs bound by SHA before integration. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，11数值/几何与18响应式组合通过；六张选定当前截图均直接实看；浏览器输入由插图前SHA绑定，完整页面验收另记。'}],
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
    assert len(rows)==5 and len(seen)==5 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-dqn-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs','check-dqn-manuscript-math.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_dqn_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_dqn_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014j.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==59
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered three topics and five new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
