"""One-time 014i registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all five teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('exploration-exploitation', 'multi-armed-bandits', 'ucb', 'thompson-sampling', 'contextual-bandits')
METHODS={'exploration-exploitation': 'Single AI author. Scoped reading: PDF46–48 and50: greedy/epsilon feedback tradeoff and task-dependent examples;55 distinguishes directed uncertainty exploration. Read2026-09-23; same2014–2015 working-draft Source retained. Author teaching page dates the course2015, not its2025 upload. Read PDF1,3–20,22,24–25,28,30,33; directly viewed20. Its bottom regret formula uses gaps instead of inverse gaps; use Auer Theorem1, not this slide, for the bound. Constant exploration, probability matching and contextual feedback only; no universal TS optimality claim. Alpha/beta success conventions follow Russo, not the reversed slide28/30 labels. Link-only, no slide reuse. 6 paired equations and four explained exercises. Checked epsilon probabilities including maximizing ties, selected greedy actions during exploration, independent arm streams, forced initialization, gap-count losses, seeded standard errors and a separate deterministic-arm lock. Summable exploration is not itself a failure theorem.', 'multi-armed-bandits': 'Single AI author. Scoped reading: PDF45–48 feedback and sample averages;51–52 incremental mean and distinction from constant-step tracking. Read2026-09-23; no replication of the Gaussian ten-arm testbed. Read physical PDF1–3 and the Fact1/Theorem1 proof on8–9; directly viewed3. Fixed independent arm reward streams in[0,1], expected regret, initialization and completed-pull clock, inverse-gap bound and union over possible sample counts. No full UCB2/epsilon proof or original benchmark replication. 6 paired equations and four explained exercises. Checked bounded selected feedback, exact count/mean updates, unobserved arms, gap-count pseudo-regret, noise decomposition and negative observed shortfall. Round-robin pseudo-regret is constant while realized reward varies; audit memory is distinguished from learner state.', 'ucb': 'Single AI author. Scoped reading: Read physical PDF1–3 and the Fact1/Theorem1 proof on8–9; directly viewed3. Fixed independent arm reward streams in[0,1], expected regret, initialization and completed-pull clock, inverse-gap bound and union over possible sample counts. No full UCB2/epsilon proof or original benchmark replication. PDF55–56 §2.6 UCB selection and limits; actual guarantee and clock convention follow Auer PDF3/8–9. Read2026-09-23; historical remarks are not current impossibility claims. Author teaching page dates the course2015, not its2025 upload. Read PDF1,3–20,22,24–25,28,30,33; directly viewed20. Its bottom regret formula uses gaps instead of inverse gaps; use Auer Theorem1, not this slide, for the bound. Constant exploration, probability matching and contextual feedback only; no universal TS optimality claim. Alpha/beta success conventions follow Russo, not the reversed slide28/30 labels. Link-only, no slide reuse. 7 paired equations and four explained exercises. Checked completed-pull clock, forced initialization, exact ties, mean-plus-radius arithmetic, inverse-gap expected bound, unit rescaling and count-derived loss. Within-arm IID and across-arm independence explicit; a fixed-prefix inequality is not treated as an adaptive confidence proof.', 'thompson-sampling': 'Single AI author. Scoped reading: Read PDF1 and13–16 of explicit2020-07-14 arXivv3; metadata separately records first preprint2017 and journal2018. Beta-Bernoulli updating, parameter rather than outcome samples, probability matching and reported simulation conditions. Figure3.1 was not visually inspected; neither the10000-run experiments nor later theory chapters were replicated/audited. Author teaching page dates the course2015, not its2025 upload. Read PDF1,3–20,22,24–25,28,30,33; directly viewed20. Its bottom regret formula uses gaps instead of inverse gaps; use Auer Theorem1, not this slide, for the bound. Constant exploration, probability matching and contextual feedback only; no universal TS optimality claim. Alpha/beta success conventions follow Russo, not the reversed slide28/30 labels. Link-only, no slide reuse. 6 paired equations and four explained exercises. Checked positive priors, selected-only binary feedback, posterior moments by exact polynomial integration, parameter versus reward draws, probability matching, seeded control and posterior-mean greedy comparison. Repeated draws do not count as feedback; no universal Bayesian optimality claim.', 'contextual-bandits': 'Single AI author. Scoped reading: Read PDF1 metadata/abstract,2§2.1,3§3.1 and5§4 including Algorithm3/Theorem1 proof; directly viewed4 Algorithm1 and§4 opening. Disjoint LinUCB and fixed accepted-count replay with i.i.d. events and uniform logging. Hybrid model and later experimental tables not audited; abstract12.5% is not a verified reproduction. Teaching alpha is a tuning parameter, not an unrestricted confidence guarantee. PDF60–61 §2.8 contextual action mapping and immediate-reward distinction from a full MDP. Read2026-09-23; implementation/replay sourced to Li2010. Author teaching page dates the course2015, not its2025 upload. Read PDF1,3–20,22,24–25,28,30,33; directly viewed20. Its bottom regret formula uses gaps instead of inverse gaps; use Auer Theorem1, not this slide, for the bound. Constant exploration, probability matching and contextual feedback only; no universal TS optimality claim. Alpha/beta success conventions follow Russo, not the reversed slide28/30 labels. Link-only, no slide reuse. 7 paired equations and four explained exercises. Checked disjoint ridge against batch regression and a hand inverse, chosen-only updates, shape domains, contextual versus fixed-action oracles, fixed accepted-count uniform replay, finite-log exhaustion and nonuniform matching bias. Toy alpha is a tuning parameter, not a general confidence guarantee.'}
CHECKS={'exploration-exploitation': [{'en': 'Checked epsilon probabilities including maximizing ties, selected greedy actions during exploration, independent arm streams, forced initialization, gap-count losses, seeded standard errors and a separate deterministic-arm lock. Summable exploration is not itself a failure theorem.', 'zh': '核epsilon同分概率、探索仍选贪心、逐臂随机流、强制初始化、gap计数损失、固定种子标准误及独立固定奖励臂锁定；探索可求和不直接证明失败。'}], 'multi-armed-bandits': [{'en': 'Checked bounded selected feedback, exact count/mean updates, unobserved arms, gap-count pseudo-regret, noise decomposition and negative observed shortfall. Round-robin pseudo-regret is constant while realized reward varies; audit memory is distinguished from learner state.', 'zh': '核有界所选反馈、计数/均值更新、未观察臂、gap计数伪遗憾、噪声分解和负观测收益差；轮流分配pseudo固定但奖励变化，区分审计内存和学习器状态。'}], 'ucb': [{'en': 'Checked completed-pull clock, forced initialization, exact ties, mean-plus-radius arithmetic, inverse-gap expected bound, unit rescaling and count-derived loss. Within-arm IID and across-arm independence explicit; a fixed-prefix inequality is not treated as an adaptive confidence proof.', 'zh': '核已完成拉取时钟、初始化、同分、均值加半径、倒数gap期望界、单位缩放和计数损失；明确臂内i.i.d./跨臂独立，不把固定前缀不等式冒充自适应置信证明。'}], 'thompson-sampling': [{'en': 'Checked positive priors, selected-only binary feedback, posterior moments by exact polynomial integration, parameter versus reward draws, probability matching, seeded control and posterior-mean greedy comparison. Repeated draws do not count as feedback; no universal Bayesian optimality claim.', 'zh': '核正先验、仅选臂二元反馈、多项式精确积分后验矩、参数与奖励抽样、概率匹配、固定种子控制及均值贪心对照；重复抽样不当新反馈，不宣称普遍贝叶斯最优。'}], 'contextual-bandits': [{'en': 'Checked disjoint ridge against batch regression and a hand inverse, chosen-only updates, shape domains, contextual versus fixed-action oracles, fixed accepted-count uniform replay, finite-log exhaustion and nonuniform matching bias. Toy alpha is a tuning parameter, not a general confidence guarantee.', 'zh': '核disjoint ridge对照批量回归和手算逆矩阵、仅选臂更新、形状定义域、情境与固定动作参照、固定接受数均匀回放、有限流耗尽及非均匀匹配偏差；教学alpha是调参，不是一般置信保证。'}]}
SOURCE_LOCATORS={'exploration-exploitation': {'rl-draft-2015': 'PDF46–48 and50: greedy/epsilon feedback tradeoff and task-dependent examples;55 distinguishes directed uncertainty exploration. Read2026-09-23; same2014–2015 working-draft Source retained.'}, 'multi-armed-bandits': {'rl-draft-2015': 'PDF45–48 feedback and sample averages;51–52 incremental mean and distinction from constant-step tracking. Read2026-09-23; no replication of the Gaussian ten-arm testbed.'}, 'ucb': {'rl-draft-2015': 'PDF55–56 §2.6 UCB selection and limits; actual guarantee and clock convention follow Auer PDF3/8–9. Read2026-09-23; historical remarks are not current impossibility claims.'}, 'thompson-sampling': {}, 'contextual-bandits': {'rl-draft-2015': 'PDF60–61 §2.8 contextual action mapping and immediate-reward distinction from a full MDP. Read2026-09-23; implementation/replay sourced to Li2010.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014i-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==82
    browser=json.loads((PENDING/'figure-evidence-014i/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014i/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014i'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;12 numeric/geometry tests and30 responsive cases passed. Ten selected current captures inspected: seven final captures directly viewed, three byte-identical to directly viewed earlier captures; actual byte identity checked. Browser inputs bound by SHA before integration. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，12数值/几何与30响应式组合通过；10张当前选定图核看，7张最终图直接查看，3张与此前所看图字节一致并实际核对；浏览器输入由插图前SHA绑定，完整页面验收另记。'}],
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
    assert len(rows)==4 and len(seen)==5 and reused=={'rl-draft-2015'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-bandit-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs','check-bandit-manuscript-math.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_bandit_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_bandit_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014i.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==92
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered five topics and four new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
