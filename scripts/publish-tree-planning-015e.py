"""One-time 015e registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all three teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('mcts', 'alphazero', 'muzero')
METHODS={'mcts': 'Single AI author. Scoped reading: ECML2006 identity located through a UT Austin course bibliography. Author PDF12 pages: read2–7 and first-page identity/abstract, viewed5. Nonstationary returns, depth, conditional bounds and negamax footnote; no full experiment or omitted-proof audit. Fixed2026-08-31 commit; read87–165 and313–471: parent decision-maker perspective, actual UCT/PUCT functions, chance nodes and solver. Brief docstrings do not replace code; Apache-2.0 identity confirmed. No upstream execution/copying or match replication. 6 paired equations and four explained exercises. UCT allocation and final recommendation are separated; current-player signs, terminal outcomes, visit budgets and rollout limits checked against an independent modulo oracle. All288 cases retained, including finite-search failures and nonmonotonic seeds. No iid-return or universal finite-budget guarantee.', 'alphazero': 'Single AI author. Scoped reading: UCL identifies an accepted manuscript, not publisher layout. Read PDF2/3/16–19 and first-page identity/abstract, viewed17: rule knowledge, PUCT, targets, noise/evaluation and differences from AlphaGo Zero. Error cancellation is author speculation; no full match-table audit or playing-strength replication. Read loop185–267/435–472, all80 evaluator lines, all91 subdirectory README lines and old docs1–87. Current JAX/Flax differs from old TF1 docs; first-player value becomes a two-player vector, unlike a current-player target convention. Not original paper code; no copying/execution. 8 paired equations and four explained exercises. Known-rule PUCT, legal masking, root noise, temperature targets and current-player returns checked. All259 parameter derivatives and eight complete self-play runs checked; separate real moves and480 updates recorded. Tiny no-draw game, fixed exploration coefficient and ordinary-parameter derivative checks do not reproduce board-game strength.', 'muzero': 'Single AI author. Scoped reading: First2019-11-19; selected v2 dated2020-02-21, not verified Nature final bytes. Read PDF2–4/12–13 and first-page identity, viewed12: h/g/f, joint unroll, reward/continuation and normalization interfaces. No full appendix or benchmark audit. Fixed v2 ancillary pseudocode; read1–40/173–235/273–307/419–540/563–610. Root legality, latent search, incoming reward/node continuation, absorbing targets and gradient scaling; placeholders make it incomplete runnable code. Reference only, no copying/execution or inferred reuse license. UCL identifies an accepted manuscript, not publisher layout. Read PDF2/3/16–19 and first-page identity/abstract, viewed17: rule knowledge, PUCT, targets, noise/evaluation and differences from AlphaGo Zero. Error cancellation is author speculation; no full match-table audit or playing-strength replication. 8 paired equations and four explained exercises. Representation, action-conditioned dynamics, reward/policy/value heads and220 parameter derivatives checked. Search cannot access the real environment; terminal-arrival reward and absorbing padding remain distinct. Eight runs retain one suboptimal seed despite coverage and correct gradients. Full-edge normalization, Monte Carlo targets and ordinary BPTT are explicit teaching differences from v2 ancillary pseudocode.'}
CHECKS={'mcts': [{'en': 'UCT allocation and final recommendation are separated; current-player signs, terminal outcomes, visit budgets and rollout limits checked against an independent modulo oracle. All288 cases retained, including finite-search failures and nonmonotonic seeds. No iid-return or universal finite-budget guarantee.', 'zh': '区分UCT分配与最终推荐；核当前玩家符号、终局结果、访问预算和rollout边界，用独立模3最优解评价全部288场景，保留有限搜索失败与非单调种子，不作iid回报或普遍有限预算保证。'}], 'alphazero': [{'en': 'Known-rule PUCT, legal masking, root noise, temperature targets and current-player returns checked. All259 parameter derivatives and eight complete self-play runs checked; separate real moves and480 updates recorded. Tiny no-draw game, fixed exploration coefficient and ordinary-parameter derivative checks do not reproduce board-game strength.', 'zh': '核已知规则PUCT、合法mask、根噪声、温度目标及当前玩家回报；核259参数导数和八完整自博弈种子，分记真实动作与480更新。无平局小任务、固定探索系数及普通参数梯度检查不是棋类棋力复现。'}], 'muzero': [{'en': 'Representation, action-conditioned dynamics, reward/policy/value heads and220 parameter derivatives checked. Search cannot access the real environment; terminal-arrival reward and absorbing padding remain distinct. Eight runs retain one suboptimal seed despite coverage and correct gradients. Full-edge normalization, Monte Carlo targets and ordinary BPTT are explicit teaching differences from v2 ancillary pseudocode.', 'zh': '核表示、动作条件动力学、reward/policy/value头与220参数导数；搜索不访问真实环境，保留到终点reward及吸收padding区别。八种子有一次次优，覆盖与梯度正确不等于最优。完整边归一、MC目标、普通BPTT与v2随文伪代码的教学差异明确。'}]}
SOURCE_LOCATORS={}
def demo_output(module):return module.experiment() if hasattr(module,'experiment') else module.train(0)
def figure_default(topic,data):return data['result'] if topic=='mcts' else data['result']['runs'][0]

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015e-integrated.json').read_text())
    assert evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==35
    browser=json.loads((PENDING/'figure-evidence-015e/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015e/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015e'/topic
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
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-23','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;9 numeric/geometry tests and18 current responsive cases passed. All nine selected current captures directly viewed; separated visit counts and signed values correct the retained initial color-scale failure. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，9数值/几何与18个当前响应式组合通过；九张当前选定图均直接实看，访问数与有符号价值分开后修正保留的初次色标错误，资产与稿件SHA绑定，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-tree-planning-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_tree_planning_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_tree_planning_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/tree_planning_article_support.py',stage/'tests/tree_planning_article_support.py')
    shutil.copyfile(ROOT/'tests/test_tree_planning_math_ml_articles.py',stage/'tests/test_tree_planning_math_ml_articles.py')
    for name in ['checkpoint-015e-drafts.json','manuscripts-015e-initial/all-seeds.json']+[f'program-templates-015e/{t}.py' for t in TOPICS]:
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
        acceptance=json.loads((PENDING/'stage-validation-015e.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==53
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
