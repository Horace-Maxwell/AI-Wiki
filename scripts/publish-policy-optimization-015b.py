"""One-time 015b registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all four teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('policy-gradients', 'reinforce', 'actor-critic', 'advantage-estimation', 'trpo', 'ppo')
METHODS={'policy-gradients': 'Single AI author. Scoped reading: Identity on PDF1; read2–4 and viewed3/4. Average reward, discounted occupancy and both compatible-approximation conditions. No later full proof audit or experiment replication. Fixed commit. Read rl_intro3 lines1–124,277–344,389–461 and VPG docs1–100: finite-horizon derivation, zero-mean score and baselines. README/license fully read; VPG code cached but unread. No upstream execution or copying. 6 paired equations and four explained exercises. Four-trajectory score gradient checked against finite differences and full-return enumeration; outer time discount, gamma0 boundary, baseline cancellation and unnormalized occupancy distinguished. Fixed support and parameter-independent environment assumptions retained; no arbitrary-critic compatibility claim.', 'reinforce': 'Single AI author. Scoped reading: Publisher metadata: May1992, Machine Learning8:229–256. Publisher PDF failed; original-paper mirror at gwern read on PDF1 for identity and4–7 in full, viewed6. Conditional baseline independence and expected gradient only; later delayed-reward chapters and appendices unaudited. Identity on PDF1; read2–4 and viewed3/4. Average reward, discounted occupancy and both compatible-approximation conditions. No later full proof audit or experiment replication. Fixed commit. Read rl_intro3 lines1–124,277–344,389–461 and VPG docs1–100: finite-horizon derivation, zero-mean score and baselines. README/license fully read; VPG code cached but unread. No upstream execution or copying. 5 paired equations and four explained exercises. Frozen policy and prior-batch baseline; exact expected episodic gradients and Bernoulli baseline-variance counterexample. All eight seeds for both variants retained. Same-state scalar variance optimum is not a whole-trajectory covariance optimum; no demonstrated general training advantage.', 'actor-critic': 'Single AI author. Scoped reading: Read PDF1–5, viewed5. Finite chains, average cost, linear critic features and two timescales. Full conditions/proof on6–7 unread; a constant-step episodic toy does not inherit that convergence result. Identity on PDF1; read2–4 and viewed3/4. Average reward, discounted occupancy and both compatible-approximation conditions. No later full proof audit or experiment replication. First2015-06-08, ICLR2016, selected v6 dated2018-10-20. Read PDF1–5, viewed5; gamma-just, TD and GAE, keeping its undiscounted-objective surrogate distinct from the ordinary discounted gradient. Later result tables and appendices unread. 6 paired equations and four explained exercises. Exact-value TD advantage identity, action-dependent next-value error and inexact terminal-baseline counterexample checked. Actor score and critic semi-gradient targets are frozen within each episode. Eight seeds and state-value errors retained; no claim to reproduce Konda two-timescale convergence.', 'advantage-estimation': 'Single AI author. Scoped reading: First2015-06-08, ICLR2016, selected v6 dated2018-10-20. Read PDF1–5, viewed5; gamma-just, TD and GAE, keeping its undiscounted-objective surrogate distinct from the ordinary discounted gradient. Later result tables and appendices unread. Read docs1–139; PyTorch ppo.py1–86,224–289,302–328. GAE, fixed old logp and early stopping; sample KL may be negative, stopping does not roll back, normalization lacks a zero-variance guard. MIT reference, no upstream execution or copying. 6 paired equations and four explained exercises. Independent finite residual sums and lambda1 telescoping match reverse GAE. Bootstrap and trace-continuation masks separately test termination, truncation, reset and simultaneous flags; endpoint value retained. Gamma-just, conditional advantage bias and start-discount objective conventions distinguished.', 'trpo': 'Single AI author. Scoped reading: Publisher confirms32nd ICML2015, PMLR37:1889–1897; PDF footer mislabels31st. Read PDF1–6, viewed3/4. Cost-minimization sign, old||new KL and distinction between maximum-state bound and average constraint. No later table or separate proof audit. Read docs1–134, TF1 trpo.py1–96,165–328 and all161 core.py lines. PyTorch file is a stub. Docs/Gaussian use new||old; categorical code uses old||new. MIT reference, no upstream execution or copying. 6 paired equations and four explained exercises. Shared-feature exact contextual-bandit surrogate and old||new KL; Fisher quadratic checked by finite differences, CG against a known linear system, zero/nonpositive curvature and actual full-step rejection/half-step acceptance. Failed search restores old parameters; mean-KL rare-state counterexample retained. No trajectory benchmark or maximum-state guarantee.', 'ppo': 'Single AI author. Scoped reading: First2017-07-20, v2 dated2017-08-28. Read PDF1–5, viewed3/5. Clipping bounds the surrogate, not ratios. Printed last-term exponents in PDF5 Eqs10/11 corrected to T-t-1 by finite expansion; no benchmark replication. Read docs1–139; PyTorch ppo.py1–86,224–289,302–328. GAE, fixed old logp and early stopping; sample KL may be negative, stopping does not roll back, normalization lacks a zero-variance guard. MIT reference, no upstream execution or copying. 6 paired equations and four explained exercises. Both advantage-sign branches checked by finite differences away from kinks; frozen old log probabilities/advantages, sampled bandit cycles and all eight seeds retained. One large update overshoots ratio and KL despite stopping; finite-sample approximate KL can be negative. Exact known baseline and no entropy/value loss clearly scoped.'}
CHECKS={'policy-gradients': [{'en': 'Four-trajectory score gradient checked against finite differences and full-return enumeration; outer time discount, gamma0 boundary, baseline cancellation and unnormalized occupancy distinguished. Fixed support and parameter-independent environment assumptions retained; no arbitrary-critic compatibility claim.', 'zh': '四轨迹得分梯度与有限差分及完整回报枚举对照；核外层时间折扣、gamma0、基线消去和未归一化访问量，保留固定支持/参数无关环境条件，不冒称任意评论家兼容。'}], 'reinforce': [{'en': 'Frozen policy and prior-batch baseline; exact expected episodic gradients and Bernoulli baseline-variance counterexample. All eight seeds for both variants retained. Same-state scalar variance optimum is not a whole-trajectory covariance optimum; no demonstrated general training advantage.', 'zh': '冻结策略与此前批基线，核回合梯度期望和Bernoulli基线方差反例；保留两组各八种子。单状态标量最优基线不冒称整轨迹协方差最优，不主张一般训练优势。'}], 'actor-critic': [{'en': 'Exact-value TD advantage identity, action-dependent next-value error and inexact terminal-baseline counterexample checked. Actor score and critic semi-gradient targets are frozen within each episode. Eight seeds and state-value errors retained; no claim to reproduce Konda two-timescale convergence.', 'zh': '核精确V的TD优势、动作相关下一值误差和错误终止基线反例；回合内冻结演员得分及评论家半梯度目标。保留八种子与状态值误差，不声称复现Konda两时间尺度收敛。'}], 'advantage-estimation': [{'en': 'Independent finite residual sums and lambda1 telescoping match reverse GAE. Bootstrap and trace-continuation masks separately test termination, truncation, reset and simultaneous flags; endpoint value retained. Gamma-just, conditional advantage bias and start-discount objective conventions distinguished.', 'zh': '有限残差和、lambda1望远镜与反向GAE一致；分别核自举/迹掩码、终止、截断、重置及同时结束，保留末值。区分gamma-just、条件优势偏差与起始折扣目标约定。'}], 'trpo': [{'en': 'Shared-feature exact contextual-bandit surrogate and old||new KL; Fisher quadratic checked by finite differences, CG against a known linear system, zero/nonpositive curvature and actual full-step rejection/half-step acceptance. Failed search restores old parameters; mean-KL rare-state counterexample retained. No trajectory benchmark or maximum-state guarantee.', 'zh': '共享特征精确上下文老虎机、old||new KL；Fisher差分、CG已知解、零/非正曲率、真实全步拒绝/半步接受和失败恢复均检查。保留平均KL稀有状态反例，不作轨迹基准或逐状态保证。'}], 'ppo': [{'en': 'Both advantage-sign branches checked by finite differences away from kinks; frozen old log probabilities/advantages, sampled bandit cycles and all eight seeds retained. One large update overshoots ratio and KL despite stopping; finite-sample approximate KL can be negative. Exact known baseline and no entropy/value loss clearly scoped.', 'zh': '远离拐点核正负优势分支有限差分，旧log概率/优势冻结，保留真实采样老虎机与八种子。大步越过ratio和KL而早停不回滚；有限样本近似KL可负。明确真实已知基线且无熵/价值损失。'}]}
SOURCE_LOCATORS={}

def demo_output(module):
    import contextlib,io
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):module.main()
    return json.loads(capture.getvalue())

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015b-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==75
    browser=json.loads((PENDING/'figure-evidence-015b/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015b/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015b'/topic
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
        assert snapshot['programSHA256']==sha(code.encode()) and same(demo_output(module),snapshot['result'])
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(snapshot['result']);new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/generative'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-23','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;16 numeric/geometry tests and36 current responsive cases passed. All twelve selected current captures directly viewed. Three groups retain initial captures; three use their actually viewed revised captures. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，16数值/几何与36个当前响应式组合通过；十二张当前选定图均直接实看；三组保留初次捕获，三组使用实际看过的修订捕获，资产与稿件SHA绑定，完整页面验收另记。'}],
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
    assert len(rows)==9 and len(seen)==9 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-policy-optimization-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs','check-policy-optimization-manuscript-math.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_policy_optimization_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_policy_optimization_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/policy_optimization_article_support.py',stage/'tests/policy_optimization_article_support.py')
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
        acceptance=json.loads((PENDING/'stage-validation-015b.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==111
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and nine new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
