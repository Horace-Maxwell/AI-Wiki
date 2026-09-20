"""One-time 013e registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all five teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('rlhf', 'reward-modeling', 'dpo', 'constitutional-ai', 'rlai-feedback')
METHODS={'rlhf': 'Single AI author. Section2.2 through2.2.4 opening; PDF5 viewed: trajectory comparisons, soft labels, negative cross-entropy and actual recipe modifications. Sections3.1/3.4; PDF5/6 viewed. SFT/comparison/reward/PPO and KL penalty. Printed positive log-sigmoid loss sign is not copied as a minimization objective; see research note. Sections3/4, PDF3/4 viewed; gradient and procedure text read. BT, KL objective, partition cancellation and DPO; v2 dated2023-12-13. Seven paired equations and four explained exercises. Finite exact-expectation policy gradients, all-logit finite differences, KL gap identity and known optimum; beta0.5 finite-step residual retained. Synthetic labels, no PPO or human-feedback collection.', 'reward-modeling': 'Single AI author. Section2.2 through2.2.4 opening; PDF5 viewed: trajectory comparisons, soft labels, negative cross-entropy and actual recipe modifications. Sections3/4, PDF3/4 viewed; gradient and procedure text read. BT, KL objective, partition cancellation and DPO; v2 dated2023-12-13. Sections2.1/2.2 and preceding best-of-n text; PDF4 viewed. Synthetic gold RM versus proxy, deterministic comparisons and recalibration; no empirical scaling fit reproduced. Seven paired equations and four explained exercises. Pairwise likelihood gradients, offset invariance, known odds, cyclic preferences, unobserved score freedom and proxy/utility reversal; no objective human-utility claim.', 'dpo': 'Single AI author. Sections3/4, PDF3/4 viewed; gradient and procedure text read. BT, KL objective, partition cancellation and DPO; v2 dated2023-12-13. Section2.2 through2.2.4 opening; PDF5 viewed: trajectory comparisons, soft labels, negative cross-entropy and actual recipe modifications. Seven paired equations and four explained exercises. Reference-ratio derivation, normalizer cancellation, all-logit finite differences, exact policy and unobserved logit/probability distinction; finite-data assumptions explicit.', 'constitutional-ai': 'Single AI author. Sections3.1/3.2 and4.1/4.2 opening; PDF7/10/11 viewed. Critique/revision, supervised stage, AI harmlessness plus human helpfulness labels and soft preference targets. Sections2.1.1/2.1.2/2.2,2.3 opening and4.3/4.4 text; PDF3/4 viewed. Order balancing, distilled/direct feedback and separate evaluation metrics; v2 dated2023-12-01. Seven paired equations and four explained exercises. Original paper retains human helpfulness labels. Rule-based arithmetic analogy separates revisions, smoothed SFT, mixed soft labels and an exact policy oracle; no actual CAI model or safety benchmark.', 'rlai-feedback': 'Single AI author. Sections2.1.1/2.1.2/2.2,2.3 opening and4.3/4.4 text; PDF3/4 viewed. Order balancing, distilled/direct feedback and separate evaluation metrics; v2 dated2023-12-01. Sections3.1/3.2 and4.1/4.2 opening; PDF7/10/11 viewed. Critique/revision, supervised stage, AI harmlessness plus human helpfulness labels and soft preference targets. Sections2.1/2.2 and preceding best-of-n text; PDF4 viewed. Synthetic gold RM versus proxy, deterministic comparisons and recalibration; no empirical scaling fit reproduced. Seven paired equations and four explained exercises. Order probabilities aligned by candidate identity; style bias survives; direct rating endpoints and distilled likelihood verified. Strict-tie convention and unequal reward scales explicit; no AI calls.'}
CHECKS={'rlhf': [{'en': 'Finite exact-expectation policy gradients, all-logit finite differences, KL gap identity and known optimum; beta0.5 finite-step residual retained. Synthetic labels, no PPO or human-feedback collection.', 'zh': '核全期望梯度、有限差分、KL差距恒等式与精确解；beta0.5残差保留，合成标签非PPO或真人试验。'}], 'reward-modeling': [{'en': 'Pairwise likelihood gradients, offset invariance, known odds, cyclic preferences, unobserved score freedom and proxy/utility reversal; no objective human-utility claim.', 'zh': '核成对梯度、平移不变、赔率、循环偏好、未见分数自由度和代理/效用逆转，不冒充客观人类效用。'}], 'dpo': [{'en': 'Reference-ratio derivation, normalizer cancellation, all-logit finite differences, exact policy and unobserved logit/probability distinction; finite-data assumptions explicit.', 'zh': '核参考概率比、归一化抵消、全梯度与精确策略，未见logit不动不等于概率不变；有限数据条件明确。'}], 'constitutional-ai': [{'en': 'Original paper retains human helpfulness labels. Rule-based arithmetic analogy separates revisions, smoothed SFT, mixed soft labels and an exact policy oracle; no actual CAI model or safety benchmark.', 'zh': '原工作保留人类有用性标签；规则算术类比分开修订、平滑SFT、混合软标签和精确策略参照，没有实际CAI模型或安全基准。'}], 'rlai-feedback': [{'en': 'Order probabilities aligned by candidate identity; style bias survives; direct rating endpoints and distilled likelihood verified. Strict-tie convention and unequal reward scales explicit; no AI calls.', 'zh': '核按候选身份对齐顺序、风格偏差保留、直接评分端点及蒸馏似然；平局约定与奖励尺度差明示，未调用AI。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013e-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==65
    browser=json.loads((PENDING/'figure-evidence-013e/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013e/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013e'/topic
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
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;10 numeric/geometry tests and30 responsive cases passed. Ten selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，10数值/几何与30响应式组合通过；实看10张最终图，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-alignment-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_alignment_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_alignment_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013e.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==75
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered five topics and six new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
