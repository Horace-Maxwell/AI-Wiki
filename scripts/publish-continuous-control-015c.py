"""One-time 015c registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all four teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('ddpg', 'td3', 'maximum-entropy-rl', 'sac')
METHODS={'ddpg': 'Single AI author. Scoped reading: Read PDF2–5, viewed4/5; supplement web lines0–266. Unnormalized occupancy, off-policy approximation and compatible action-gradient conditions; no full experiment or appendix audit. First2015-09-09, ICLR2016; selected v6 dated2019-07-05. Read PDF2–5, viewed5: replay, deterministic chain-rule updates, targets and exploration. No benchmark replication or later-table audit. Docs1–258, main PyTorch file162–284, all61 core lines; rho convention, detached targets, actor gradients through Q and old Gym timeout handling. Fixed commit; reference only, no upstream execution or copying. 6 paired equations and four explained exercises. Deterministic chain-rule/action derivatives checked by finite differences; replay surrogate distinguished from start-state gradient. Critic/actor/target order, true termination versus collection limits and target interpolation tested. Eight actual low-dimensional two-step runs retained, not deep-network or robot reproduction.', 'td3': 'Single AI author. Scoped reading: PMLR80:1587–1596. Read PDF2–6, viewed6: correlated critics, underestimation, delay and smoothing. Eqs14/15 and code resolve Algorithm1 state/divisibility notation and missing gamma in Eq13; no complete benchmark or supplement audit. Docs1–28 and32–140, main file181–325, all62 core lines; two clips, twin Q, Q1 actor and local update clock. Fixed commit; reference only, no upstream execution or copying. 6 paired equations and four explained exercises. Separate noise/action clips, twin target minimum, Q1 actor and persistent delayed clock tested. Independent versus correlated error counterexample and all eight runs retained. No certified lower bound or meaningful return advantage over DDPG demonstrated in this teaching task.', 'maximum-entropy-rl': 'Single AI author. Scoped reading: PMLR70:1352–1361. Read PDF2–4: soft Q/V, partition function and boundedness conditions. No complete SVGD implementation or experiment audit; finite-action teaching and independent log-estimation checks are separately labeled. PMLR80:1861–1870. Read PDF3–5: exact finite-action theory versus approximate training, explicit V/target V, twin Q and reparameterization. Full appendices and benchmark replication excluded. 6 paired equations and four explained exercises. Finite-action soft Bellman iteration, KL variational identity, log-sum-exp bounds, reward shifts and residual contraction checked, with an independent two-state linear solve. Soft value includes entropy; finite table guarantees do not transfer automatically to neural or continuous-density settings.', 'sac': 'Single AI author. Scoped reading: PMLR80:1861–1870. Read PDF3–5: exact finite-action theory versus approximate training, explicit V/target V, twin Q and reparameterization. Full appendices and benchmark replication excluded. First2018-12-13, v2 dated2019-01-29. Read PDF4–8 and16, viewed6: target Q, current stochastic actor, dual temperature and tanh Jacobian. Eq9 resolves Eq7 Q(s,s) notation; no complete proof audit or robot replication. Docs1–236, main file179–323, all98 core lines; fixed alpha, current policy, stable tanh density and normalized action coordinates. Fixed commit; reference only, no upstream execution or copying. 7 paired equations and four explained exercises. Later no-V SAC uses current-policy next actions, twin critics and fixed alpha in the original teaching program. Pathwise gradients, stable tanh/scaling Jacobians, density quadrature, clipping and temperature-direction examples tested. Eight seeds preserve stochastic reward, soft return and deterministic evaluation separately; automatic temperature was not trained.'}
CHECKS={'ddpg': [{'en': 'Deterministic chain-rule/action derivatives checked by finite differences; replay surrogate distinguished from start-state gradient. Critic/actor/target order, true termination versus collection limits and target interpolation tested. Eight actual low-dimensional two-step runs retained, not deep-network or robot reproduction.', 'zh': '核确定性链式动作梯度与差分、回放代理和起点目标区别、评论家/演员/目标顺序、真终止与截断及软更新；保留八个低维两步训练种子，不冒充深网络/机器人复现。'}], 'td3': [{'en': 'Separate noise/action clips, twin target minimum, Q1 actor and persistent delayed clock tested. Independent versus correlated error counterexample and all eight runs retained. No certified lower bound or meaningful return advantage over DDPG demonstrated in this teaching task.', 'zh': '核噪声/动作两次裁剪、双目标Q最小值、Q1演员和持久延迟时钟；保留独立/相关误差反例及八种子。本教学任务不提供真实下界或有意义的DDPG对比收益优势。'}], 'maximum-entropy-rl': [{'en': 'Finite-action soft Bellman iteration, KL variational identity, log-sum-exp bounds, reward shifts and residual contraction checked, with an independent two-state linear solve. Soft value includes entropy; finite table guarantees do not transfer automatically to neural or continuous-density settings.', 'zh': '核有限动作软Bellman、KL变分恒等式、log-sum-exp界、评分平移与残差压缩，独立二元线性求值交叉检查；软价值含熵，不把有限表格保证套到神经网络或连续密度。'}], 'sac': [{'en': 'Later no-V SAC uses current-policy next actions, twin critics and fixed alpha in the original teaching program. Pathwise gradients, stable tanh/scaling Jacobians, density quadrature, clipping and temperature-direction examples tested. Eight seeds preserve stochastic reward, soft return and deterministic evaluation separately; automatic temperature was not trained.', 'zh': '后续无V版采用当前策略下一动作和双评论家，原创程序固定alpha；核路径梯度、稳定tanh/缩放Jacobian、密度积分、裁剪和独立温度方向例。八种子分开保存随机奖励/软回报/确定性评价，未训练自动温度。'}]}
SOURCE_LOCATORS={}

def demo_output(module):
 return [module.solve(a) for a in (0.01,0.1,0.5,1.0)] if module.__name__=='maximum-entropy-rl' else module.train()
def figure_default(topic,data):
 return data['result']['runs'][0]['td3'] if topic=='td3' else data['result']['runs'][0] if topic=='sac' else data['result']

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015c-integrated.json').read_text())
    assert evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==36
    browser=json.loads((PENDING/'figure-evidence-015c/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015c/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015c'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;10 numeric/geometry tests and24 current responsive cases passed. All eight selected current captures directly viewed; all four groups use the checked initial captures. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，10数值/几何与24个当前响应式组合通过；八张当前选定图均直接实看，四组使用已检查的初次捕获，资产与稿件SHA绑定，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-continuous-control-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_continuous_control_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_continuous_control_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/continuous_control_article_support.py',stage/'tests/continuous_control_article_support.py')
    shutil.copyfile(ROOT/'tests/test_continuous_control_math_ml_articles.py',stage/'tests/test_continuous_control_math_ml_articles.py')
    for name in ['checkpoint-015c-drafts.json','manuscripts-015c-initial/all-seeds.json']+[f'program-templates-015c/{t}.py' for t in TOPICS]:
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
        acceptance=json.loads((PENDING/'stage-validation-015c.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==60
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and nine new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
