"""One-time 012d registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('ddpm', 'ddim', 'score-matching', 'score-sde')
METHODS={'ddpm': 'Single AI author checked DDPM v2 selected equations5-14, algorithms1-2 and fixed author posterior/sampling code. Ten paired equations/four explained exercises; original48-parameter population Gaussian regression with all gradients, posterior precision, KL weighting and reverse-variance/prior counterexamples. No image benchmark or endpoint decoder reproduction.', 'ddim': 'Single AI author checked DDIM v4 selected theorem1 conditions, update/subsequence and fixed author sampler. Eight paired equations/four explained exercises; original analytic Gaussian denoiser, skipped transitions, eta, one-jump conditional-mean variance and finite-step/prior effects. Positive-variance theorem and eta-zero limit separated; no neural training or image reproduction.', 'score-matching': 'Single AI author checked Hyvarinen2005 theorem1/boundary assumptions and Vincent2011 section4.2. Eleven paired equations/four explained exercises; original quartic energy, all3 parameter gradients of implicit/DSM objectives, independent Fisher integration, smoothed target and uniform-boundary counterexample. No asymptotic theorem or image reproduction.', 'score-sde': 'Single AI author checked Score SDE v2 official HTML selected sections3/4.3/D.2 and fixed author JAX reverse/loss/Euler files. Ten paired equations/four explained exercises; exact Gaussian score isolates reverse-clock signs, half-score probability flow, independent Jacobian/log density and EM/RK4 errors. State-independent scalar diffusion only; no neural-score training.'}
CHECKS={'ddpm': [{'en': 'Single AI author checked DDPM v2 selected equations5-14, algorithms1-2 and fixed author posterior/sampling code. Ten paired equations/four explained exercises; original48-parameter population Gaussian regression with all gradients, posterior precision, KL weighting and reverse-variance/prior counterexamples. No image benchmark or endpoint decoder reproduction.', 'zh': '核48参数梯度、高斯后验独立完成平方、KL/MSE权重、条件期望、三方差策略、终端先验与采样矩；区分末步展示与连续高斯参考。'}], 'ddim': [{'en': 'Single AI author checked DDIM v4 selected theorem1 conditions, update/subsequence and fixed author sampler. Eight paired equations/four explained exercises; original analytic Gaussian denoiser, skipped transitions, eta, one-jump conditional-mean variance and finite-step/prior effects. Positive-variance theorem and eta-zero limit separated; no neural training or image reproduction.', 'zh': '核累计alpha、跳步/eta及端点、确定性条件、一步条件均值方差、有限步与标准先验差异；明确正方差定理与零方差极限，不复用不同日程的DDPM参数。'}], 'score-matching': [{'en': 'Single AI author checked Hyvarinen2005 theorem1/boundary assumptions and Vincent2011 section4.2. Eleven paired equations/four explained exercises; original quartic energy, all3 parameter gradients of implicit/DSM objectives, independent Fisher integration, smoothed target and uniform-boundary counterexample. No asymptotic theorem or image reproduction.', 'zh': '核三参数隐式/DSM梯度、配分函数与空间导数、独立Fisher积分、3.125常数、平滑目标与uniform边界反例；a正值保证本四次能量可积分。'}], 'score-sde': [{'en': 'Single AI author checked Score SDE v2 official HTML selected sections3/4.3/D.2 and fixed author JAX reverse/loss/Euler files. Ten paired equations/four explained exercises; exact Gaussian score isolates reverse-clock signs, half-score probability flow, independent Jacobian/log density and EM/RK4 errors. State-independent scalar diffusion only; no neural-score training.', 'zh': '核反向时钟符号、半score漂移、独立连续矩/雅可比/似然符号、EM离散矩及RK4收敛、错误删噪漂移；精确高斯score不冒充神经训练。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012d-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==83
    browser=json.loads((PENDING/'figure-evidence-012d/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012d/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012d'/topic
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
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Fifteen numeric/geometry tests and24 responsive cases passed; eight final Chinese-mobile/English-desktop screenshots actually inspected. Axis and evidence corrections retained. Full article-page acceptance recorded separately.', 'zh': '每题四张计算SVG；15数值/几何与24响应式组合通过，实看8张最终中文手机/英文桌面图。轴标及证据修订保留；完整文章页面验收另记。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen={}
    for meta in metadata.values():
        for s in meta['sources']:
            if s['id'] in seen:
                assert seen[s['id']]==s,('Conflicting shared source',s['id'])
                continue
            assert not re.search(r"['\"]"+re.escape(s['id'])+r"['\"]",original),s['id']
            seen[s['id']]=s;values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==10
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
    (stage/'scripts').mkdir();(stage/'tests').mkdir()
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-diffusion-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_diffusion_figures.py',ROOT/'tests/test_diffusion_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012d.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==91
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and ten deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
