"""One-time 014h registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('monte-carlo-rl', 'temporal-difference', 'sarsa', 'n-step-returns', 'eligibility-traces', 'td-lambda')
METHODS={'monte-carlo-rl': 'Single AI author. Scoped reading: PDF127–129 chapter5 opening/§5.1: complete episodic returns, first/every visits and iid versus dependent samples. Read2026-09-23. Author teaching page identifies the 2015 course; 2025 upload path is not the lecture year. Read PDF1,3–7,10–13,16–18,29,32,35,37,40–45. MC visit conventions, incremental means, TD targets, n-step returns, accumulating traces and explicitly offline equivalence. General bias/variance summaries are teaching heuristics, not unconditional variance or efficiency theorems. No slides/images copied. 6 paired equations and four explained exercises. Checked backward returns by direct sums, chronological first visits, repeat counts, episode reset, missing samples, incomplete-episode failure, seeded training and independent evaluation. Hand path and training policy are different experiments.', 'temporal-difference': "Single AI author. Scoped reading: PDF158–159 §6.1 sample backups, TD(0) and fixed-policy target; PDF167–168 cautions about batch versus online comparisons. Read2026-09-23. Author teaching page identifies the 2015 course; 2025 upload path is not the lecture year. Read PDF1,3–7,10–13,16–18,29,32,35,37,40–45. MC visit conventions, incremental means, TD targets, n-step returns, accumulating traces and explicitly offline equivalence. General bias/variance summaries are teaching heuristics, not unconditional variance or efficiency theorems. No slides/images copied. Read physical PDF1–2 only: journal identity, received1987/revised1988, successive-prediction idea, earlier systems and the author's claim of special-case formal results. Did not inspect the full convergence proofs or reproduce experiments; do not present broad abstract superiority claims as universal guarantees. 6 paired equations and four explained exercises. Checked ordered TD updates, two-episode reward propagation, true termination versus cutoff bootstrap, diminishing visit steps and seeded training. Exact arithmetic verifies conditional bias and an unbiased TD target with larger variance than a return.", 'sarsa': 'Single AI author. Scoped reading: PDF168–169 §6.4/Fig6.9: state-action transitions, carried action, terminal row zero; old draft personal-communication convergence remark is not a new published proof. Read2026-09-23. Read PDF5,11,15,20,23 and visually inspected the image-only algorithm on PDF22. On/off-policy distinction, epsilon exploration, carried next action, GLIE and step-size conditions. Infinite state-action visitation is a separate assumption; a decaying epsilon schedule alone is not proved sufficient for arbitrary MDPs. Course year from author teaching page; no benchmark replication. 6 paired equations and four explained exercises. Checked sampled-action targets, pre-update action reuse, greedy tie sampling, epsilon endpoints, terminal and cutoff actions, seeded control and a separate fixed-epsilon policy oracle. Fixed epsilon is not GLIE; action values are not state values.', 'n-step-returns': 'Single AI author. Scoped reading: PDF183–184 §7.1, viewed183. Eq7.1 visibly omits the reward after gamma²; use the correct indexed sum, cross-checked with Silver PDF32 and direct arithmetic. Read2026-09-23. Author teaching page identifies the 2015 course; 2025 upload path is not the lecture year. Read PDF1,3–7,10–13,16–18,29,32,35,37,40–45. MC visit conventions, incremental means, TD targets, n-step returns, accumulating traces and explicitly offline equivalence. General bias/variance summaries are teaching heuristics, not unconditional variance or efficiency theorems. No slides/images copied. 6 paired equations and four explained exercises. Checked fixed-table target matrices, online bootstrap timing, terminal flush, large horizons, cutoff, integer-domain validation and update availability. Exact exhaustive paths verify a fixed-table bias bound; no adaptive-table theorem is claimed.', 'eligibility-traces': "Single AI author. Scoped reading: PDF191–192 §7.3/Fig7.7 decay, accumulating traces, TD updates; PDF194–195 replacing traces and online/offline distinction. Read2026-09-23. Author teaching page identifies the 2015 course; 2025 upload path is not the lecture year. Read PDF1,3–7,10–13,16–18,29,32,35,37,40–45. MC visit conventions, incremental means, TD targets, n-step returns, accumulating traces and explicitly offline equivalence. General bias/variance summaries are teaching heuristics, not unconditional variance or efficiency theorems. No slides/images copied. Read PDF1–3, with PDF2–3 visually inspected, and PMLR publication metadata. Frozen-within-episode forward/backward equality, changed online estimates, conventional accumulating/replacing traces and alpha folded into the paper's trace. New online equivalence is an author claim from the introduction; algorithm/proof later in the paper and empirical comparisons were not audited or implemented here. 6 paired equations and four explained exercises. Checked accumulating versus replacing traces at repeated states, nonzero initial values, shared final TD errors, lambda zero, trace decay and episode reset. Tabular conventional traces only; no Dutch trace or true-online implementation.", 'td-lambda': "Single AI author. Scoped reading: PDF187 §7.2 finite lambda-return tail; PDF191–192 and195–196 §7.3–7.4 offline equality, online differences and true-online context. New algorithm theorem not independently audited. Read2026-09-23. Read PDF1–3, with PDF2–3 visually inspected, and PMLR publication metadata. Frozen-within-episode forward/backward equality, changed online estimates, conventional accumulating/replacing traces and alpha folded into the paper's trace. New online equivalence is an author claim from the introduction; algorithm/proof later in the paper and empirical comparisons were not audited or implemented here. 7 paired equations and four explained exercises. Checked finite mixture tail weights and sum, all lambda endpoints, forward-backward equality under frozen values, Fraction return enumeration and ordinary online discrepancies. Complete episodes only; no equivalence claim for changing online tables or TD(1) sample means."}
CHECKS={'monte-carlo-rl': [{'en': 'Checked backward returns by direct sums, chronological first visits, repeat counts, episode reset, missing samples, incomplete-episode failure, seeded training and independent evaluation. Hand path and training policy are different experiments.', 'zh': '直接求和核逆推回报、时间顺序首次访问、重复计数、回合重置、无样本、未完成回合报错、固定种子训练与独立评估；手算轨迹与训练策略是两个实验。'}], 'temporal-difference': [{'en': 'Checked ordered TD updates, two-episode reward propagation, true termination versus cutoff bootstrap, diminishing visit steps and seeded training. Exact arithmetic verifies conditional bias and an unbiased TD target with larger variance than a return.', 'zh': '核顺序TD更新、两回合奖励传播、终止与截断自举、递减访问步长和固定种子训练；精确算术核条件偏差及无偏TD目标方差仍可更大的反例。'}], 'sarsa': [{'en': 'Checked sampled-action targets, pre-update action reuse, greedy tie sampling, epsilon endpoints, terminal and cutoff actions, seeded control and a separate fixed-epsilon policy oracle. Fixed epsilon is not GLIE; action values are not state values.', 'zh': '核采样动作目标、更新前动作复用、贪心同分采样、epsilon端点、终止/截断动作、固定种子控制与独立固定epsilon策略参照；固定epsilon不是GLIE，动作价值不是状态价值。'}], 'n-step-returns': [{'en': 'Checked fixed-table target matrices, online bootstrap timing, terminal flush, large horizons, cutoff, integer-domain validation and update availability. Exact exhaustive paths verify a fixed-table bias bound; no adaptive-table theorem is claimed.', 'zh': '核固定表目标矩阵、在线自举时机、终止收尾、大步数、截断、整数定义域和更新可用时刻；精确穷举路径核固定表偏差界，不称为自适应表定理。'}], 'eligibility-traces': [{'en': 'Checked accumulating versus replacing traces at repeated states, nonzero initial values, shared final TD errors, lambda zero, trace decay and episode reset. Tabular conventional traces only; no Dutch trace or true-online implementation.', 'zh': '核重复状态累积/替换迹、非零初值、相同最终TD误差、lambda零、迹衰减与回合重置；仅表格普通迹，没有Dutch迹或true-online实现。'}], 'td-lambda': [{'en': 'Checked finite mixture tail weights and sum, all lambda endpoints, forward-backward equality under frozen values, Fraction return enumeration and ordinary online discrepancies. Complete episodes only; no equivalence claim for changing online tables or TD(1) sample means.', 'zh': '核有限混合尾权重与总和、lambda端点、冻结价值下前后向相等、Fraction回报枚举与普通在线差异；仅完整回合，不宣称在线变表或TD(1)与样本平均等价。'}]}
SOURCE_LOCATORS={'monte-carlo-rl': {'rl-draft-2015': 'PDF127–129 chapter5 opening/§5.1: complete episodic returns, first/every visits and iid versus dependent samples. Read2026-09-23.'}, 'temporal-difference': {'rl-draft-2015': 'PDF158–159 §6.1 sample backups, TD(0) and fixed-policy target; PDF167–168 cautions about batch versus online comparisons. Read2026-09-23.'}, 'sarsa': {'rl-draft-2015': 'PDF168–169 §6.4/Fig6.9: state-action transitions, carried action, terminal row zero; old draft personal-communication convergence remark is not a new published proof. Read2026-09-23.'}, 'n-step-returns': {'rl-draft-2015': 'PDF183–184 §7.1, viewed183. Eq7.1 visibly omits the reward after gamma²; use the correct indexed sum, cross-checked with Silver PDF32 and direct arithmetic. Read2026-09-23.'}, 'eligibility-traces': {'rl-draft-2015': 'PDF191–192 §7.3/Fig7.7 decay, accumulating traces, TD updates; PDF194–195 replacing traces and online/offline distinction. Read2026-09-23.'}, 'td-lambda': {'rl-draft-2015': 'PDF187 §7.2 finite lambda-return tail; PDF191–192 and195–196 §7.3–7.4 offline equality, online differences and true-online context. New algorithm theorem not independently audited. Read2026-09-23.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014h-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==87
    browser=json.loads((PENDING/'figure-evidence-014h/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014h/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014h'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;12 numeric/geometry tests and36 responsive cases passed. All twelve selected current captures directly viewed; browser inputs bound by SHA before integration. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，12数值/几何与36响应式组合通过；12张当前选定图均直接实看，浏览器输入由插图前SHA绑定，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-mc-td-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_mc_td_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_mc_td_figure_bindings_ml_articles.py',ROOT/'tests/test_mc_td_math_claims_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014h.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==99
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and four new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
