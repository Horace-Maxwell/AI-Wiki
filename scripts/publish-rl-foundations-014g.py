"""One-time 014g registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('reinforcement-learning', 'rewards-returns', 'policies-values', 'policy-evaluation', 'policy-iteration', 'value-iteration')
METHODS={'reinforcement-learning': 'Single AI author. Scoped reading: PDF1 identity;15–16 interaction and supervised-learning contrast;73–75 episodic/discounted returns and zero-reward absorbing completion;84 policy/value definitions. Read2026-09-23; exact existing2014–2015 working-draft Source object retained. Read physical PDF1–2: identity, publication month, interaction framing, behavioral search versus value-based methods and delayed consequences. No full survey, original benchmark reproduction or source-figure reuse. 5 paired equations and four explained exercises. Checked independent trace returns, stochastic branches, terminal versus cutoff flags, interface-only learning, seeds, counts and held-out evaluation. Three predefined rules, not general Q-learning; the model oracle is not used by the learner.', 'rewards-returns': 'Single AI author. Scoped reading: PDF71 reward hypothesis framed as a hypothesis,73–75 return/discount/absorbing completion. Read2026-09-23, not the completed2018 edition. Text extraction was unreadable; directly viewed PDF1,3,4. Identity, additive shaping, finite-state/proper-episode conditions and Theorem1 potential difference. No proof of necessity, benchmark, bicycle experiment or unrestricted reward-invariance claim audited. Tutorial separately derives the finite-trajectory boundary term. 7 paired equations and four explained exercises. Checked finite backward returns against direct sums, discount endpoints, variable-length shift reversal, positive scaling, potential telescoping including nonzero endpoints, bootstrap cutoff and a tight geometric tail.', 'policies-values': 'Single AI author. Scoped reading: PDF84 definitions3.10–3.11,104–105 fixed-policy expectation/backups; occupancy is an original finite-matrix derivation from those equations. Read2026-09-23. Read PDF167–168,173–175,179–180 and182–185; viewed175. Bounded discounted costs, policy/optimality operators, contraction, residual certificate and PI/VI. Diagrams181/184 were only partially legible as text. Tutorial switches cost minimization to reward maximization; affine reward-plus-transition maps are not called linear. 7 paired equations and four explained exercises. Checked all deterministic policy values against independent rational elimination, v as the policy average of q, discounted occupancy by independent distribution accumulation, terminal mass and whole-policy versus per-visit mixing.', 'policy-evaluation': 'Single AI author. Scoped reading: PDF104–105 §4.1 policy evaluation, known dynamics, simultaneous equations and two-array versus in-place sweeps. Read2026-09-23. Read PDF167–168,173–175,179–180 and182–185; viewed175. Bounded discounted costs, policy/optimality operators, contraction, residual certificate and PI/VI. Diagrams181/184 were only partially legible as text. Tutorial switches cost minimization to reward maximization; affine reward-plus-transition maps are not called linear. 6 paired equations and four explained exercises. Checked fixed-policy linear solves against fraction oracles, synchronous and in-place sweep order, each current residual certificate, zero discount, initial values and explicit budget failure. In-place updates retain the old diagonal component rather than performing exact row solves.', 'policy-iteration': 'Single AI author. Scoped reading: PDF108–111 §4.2–4.3 improvement, monotonic sequence and Fig4.3 explicit tie-cycling warning; viewed111. Read2026-09-23. Read PDF167–168,173–175,179–180 and182–185; viewed175. Bounded discounted costs, policy/optimality operators, contraction, residual certificate and PI/VI. Diagrams181/184 were only partially legible as text. Tutorial switches cost minimization to reward maximization; affine reward-plus-transition maps are not called linear. 6 paired equations and four explained exercises. Checked every deterministic starting rule, the full two-improvement chain, value monotonicity, exact-tie incumbents, tolerance counterexample and residual bound. Floating-point tolerance is distinct from the exact finite-policy theorem.', 'value-iteration': 'Single AI author. Scoped reading: PDF114–115 §4.4/fig4.5 optimality backups, stopping and policy extraction. MIT175 supports contraction certificate; the greedy-policy bound is derived explicitly in the tutorial. Read2026-09-23. Read PDF167–168,173–175,179–180 and182–185; viewed175. Bounded discounted costs, policy/optimality operators, contraction, residual certificate and PI/VI. Diagrams181/184 were only partially legible as text. Tutorial switches cost minimization to reward maximization; affine reward-plus-transition maps are not called linear. 7 paired equations and four explained exercises. Checked full optimality backups, enumerated policy optimum, discount endpoints, unchanged early actions with changing values, every residual certificate, greedy-policy loss bound and budget failure. The policy-loss bound is derived in the article, not attributed to an unread source theorem.'}
CHECKS={'reinforcement-learning': [{'en': 'Checked independent trace returns, stochastic branches, terminal versus cutoff flags, interface-only learning, seeds, counts and held-out evaluation. Three predefined rules, not general Q-learning; the model oracle is not used by the learner.', 'zh': '独立复算轨迹回报、随机分支、终止/截断、仅接口学习、种子、计数与独立评估。只搜索三条预定义规则，不冒充完整Q-learning；模型参照不参与学习。'}], 'rewards-returns': [{'en': 'Checked finite backward returns against direct sums, discount endpoints, variable-length shift reversal, positive scaling, potential telescoping including nonzero endpoints, bootstrap cutoff and a tight geometric tail.', 'zh': '有限逆推对照直接求和，核折扣端点、变长平移反转、正缩放、含非零终点的势望远镜和、截断自举及紧几何尾界。'}], 'policies-values': [{'en': 'Checked all deterministic policy values against independent rational elimination, v as the policy average of q, discounted occupancy by independent distribution accumulation, terminal mass and whole-policy versus per-visit mixing.', 'zh': '所有确定性策略值对照独立分数消元，核v为q的策略平均、占据分布独立累计、终止质量、整策略与逐到访混合。'}], 'policy-evaluation': [{'en': 'Checked fixed-policy linear solves against fraction oracles, synchronous and in-place sweep order, each current residual certificate, zero discount, initial values and explicit budget failure. In-place updates retain the old diagonal component rather than performing exact row solves.', 'zh': '线性解对照分数参照，核同步/原地扫描顺序、每次当前残差证书、零折扣、初值及预算失败。原地保留旧对角分量，不冒充精确逐行求解。'}], 'policy-iteration': [{'en': 'Checked every deterministic starting rule, the full two-improvement chain, value monotonicity, exact-tie incumbents, tolerance counterexample and residual bound. Floating-point tolerance is distinct from the exact finite-policy theorem.', 'zh': '核全部确定性初始规则、两次改进链、价值单调性、精确同分保留、容差反例及残差界；区分浮点容差与精确有限策略定理。'}], 'value-iteration': [{'en': 'Checked full optimality backups, enumerated policy optimum, discount endpoints, unchanged early actions with changing values, every residual certificate, greedy-policy loss bound and budget failure. The policy-loss bound is derived in the article, not attributed to an unread source theorem.', 'zh': '核完整最优备份、枚举策略最优值、折扣端点、早期动作相同但值改变、每次残差证书、贪心损失界及预算失败；策略损失界在正文推导，不归到未读来源定理。'}]}
SOURCE_LOCATORS={'reinforcement-learning': {'rl-draft-2015': 'PDF1 identity;15–16 interaction and supervised-learning contrast;73–75 episodic/discounted returns and zero-reward absorbing completion;84 policy/value definitions. Read2026-09-23; exact existing2014–2015 working-draft Source object retained.'}, 'rewards-returns': {'rl-draft-2015': 'PDF71 reward hypothesis framed as a hypothesis,73–75 return/discount/absorbing completion. Read2026-09-23, not the completed2018 edition.'}, 'policies-values': {'rl-draft-2015': 'PDF84 definitions3.10–3.11,104–105 fixed-policy expectation/backups; occupancy is an original finite-matrix derivation from those equations. Read2026-09-23.'}, 'policy-evaluation': {'rl-draft-2015': 'PDF104–105 §4.1 policy evaluation, known dynamics, simultaneous equations and two-array versus in-place sweeps. Read2026-09-23.'}, 'policy-iteration': {'rl-draft-2015': 'PDF108–111 §4.2–4.3 improvement, monotonic sequence and Fig4.3 explicit tie-cycling warning; viewed111. Read2026-09-23.'}, 'value-iteration': {'rl-draft-2015': 'PDF114–115 §4.4/fig4.5 optimality backups, stopping and policy extraction. MIT175 supports contraction certificate; the greedy-policy bound is derived explicitly in the tutorial. Read2026-09-23.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014g-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==84
    browser=json.loads((PENDING/'figure-evidence-014g/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014g/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014g'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;12 numeric/geometry tests and36 responsive cases passed. Twelve selected current captures visually checked: eight byte-identical to viewed initial images and four reviewed final images; line-wrap revisions retained. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，12数值/几何与36响应式组合通过；12张当前选定图实看，其中8张与初图字节相同、4张最终图重新实看，分行修订已保全，完整页面验收另记。'}],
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
    assert len(rows)==3 and len(seen)==4 and reused=={'rl-draft-2015'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-rl-foundations-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_rl_foundations_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_rl_foundations_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014g.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==96
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and three new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
