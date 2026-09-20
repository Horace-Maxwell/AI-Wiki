"""One-time 012e registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('classifier-free-guidance', 'latent-diffusion', 'diffusion-transformers', 'flow-matching', 'rectified-flow', 'consistency-models')
METHODS={'classifier-free-guidance': 'Single AI author checked CFG selected section3 and algorithms1/2, plus fixed CompVis DDIM guidance code. Six paired equations and four explained exercises; original exact two-Gaussian fixed-time density tilt, Bayes score identity, normalized moments, quadrature and scale convention. Not a learned null-condition network or proof of complete guided sampler marginals.', 'latent-diffusion': 'Single AI author checked LDM v2 sections3.1-3.3 and fixed CompVis stage/scaling/cross-attention code. Six paired equations and four explained exercises; original population PCA codec and exact Gaussian latent reverse chain, rank error, scalar normalization, inverse-scale omission and attention dimensions. No perceptual autoencoder or image benchmark training.', 'diffusion-transformers': 'Single AI author checked DiT v2 selected preliminaries/section3.2 and fixed author models.py. Six paired equations and four explained exercises; original frozen single-head block and16 trained readout weights, all gradients, independent least-squares prediction, zero gates, patch/token complexity and interleaved channels. The second output channel is a zero control, not a learned variance.', 'flow-matching': 'Single AI author checked Flow Matching v2 selected sections3-4/theorems1-3 and fixed later-maintained affine path/scheduler code. Eight paired equations and four explained exercises;34-parameter Gaussian population regression, all gradients, conditional-variance loss gap, independent least squares, RK4 and interpolation-error floor. Positive residual endpoint noise and zero-floor library path distinguished; no image or general optimal-transport reproduction.', 'rectified-flow': 'Single AI author checked Rectified Flow v1 section2.1 and selected section3 definitions/theorems, plus fixed author loss and epsilon-shift Euler code. Seven paired equations and four explained exercises; analytic Gaussian marginal flow, independent weighted regression, coupling costs, Euler collapse and exact-pair reflow. One-step exactness restricted to this construction; not a neural reflow or global optimality claim.', 'consistency-models': 'Single AI author checked Consistency Models v1 selected sections2-5/algorithms1-3 and fixed author boundary/teacher/target code. Eight paired equations and four explained exercises;16-parameter affine student, held-target gradients, EMA, exact/Euler teacher bias, positive epsilon endpoint, multistep noise and prior mismatch. No consistency-training theorem replication or image benchmark.'}
CHECKS={'classifier-free-guidance': [{'en': 'Single AI author checked CFG selected section3 and algorithms1/2, plus fixed CompVis DDIM guidance code. Six paired equations and four explained exercises; original exact two-Gaussian fixed-time density tilt, Bayes score identity, normalized moments, quadrature and scale convention. Not a learned null-condition network or proof of complete guided sampler marginals.', 'zh': '核固定时间密度、Bayes隐式分类器、积分矩、s=w+1及正负条件；不把各时刻倾斜当成完整反向过程保证。'}], 'latent-diffusion': [{'en': 'Single AI author checked LDM v2 sections3.1-3.3 and fixed CompVis stage/scaling/cross-attention code. Six paired equations and four explained exercises; original population PCA codec and exact Gaussian latent reverse chain, rank error, scalar normalization, inverse-scale omission and attention dimensions. No perceptual autoencoder or image benchmark training.', 'zh': '核总体PCA丢失方差、缩放不等于白化、逆缩放、精确潜高斯链采样和注意力尺寸；不冒充感知编解码器。'}], 'diffusion-transformers': [{'en': 'Single AI author checked DiT v2 selected preliminaries/section3.2 and fixed author models.py. Six paired equations and four explained exercises; original frozen single-head block and16 trained readout weights, all gradients, independent least-squares prediction, zero gates, patch/token complexity and interleaved channels. The second output channel is a zero control, not a learned variance.', 'zh': '核16参数差分、最小二乘读出、门控恒等、patch逆排列与逐像素通道交错；零第二通道不是学得方差。'}], 'flow-matching': [{'en': 'Single AI author checked Flow Matching v2 selected sections3-4/theorems1-3 and fixed later-maintained affine path/scheduler code. Eight paired equations and four explained exercises;34-parameter Gaussian population regression, all gradients, conditional-variance loss gap, independent least squares, RK4 and interpolation-error floor. Positive residual endpoint noise and zero-floor library path distinguished; no image or general optimal-transport reproduction.', 'zh': '核34参数差分、条件方差常数、独立最小二乘、正终端噪声、RK4收敛及时间插值误差；区分条件OT与边缘最优运输。'}], 'rectified-flow': [{'en': 'Single AI author checked Rectified Flow v1 section2.1 and selected section3 definitions/theorems, plus fixed author loss and epsilon-shift Euler code. Seven paired equations and four explained exercises; analytic Gaussian marginal flow, independent weighted regression, coupling costs, Euler collapse and exact-pair reflow. One-step exactness restricted to this construction; not a neural reflow or global optimality claim.', 'zh': '核独立回归、连续边缘、耦合平方成本、Euler一步方差塌缩和精确配对reflow；一步精确只限本高斯构造。'}], 'consistency-models': [{'en': 'Single AI author checked Consistency Models v1 selected sections2-5/algorithms1-3 and fixed author boundary/teacher/target code. Eight paired equations and four explained exercises;16-parameter affine student, held-target gradients, EMA, exact/Euler teacher bias, positive epsilon endpoint, multistep noise and prior mismatch. No consistency-training theorem replication or image benchmark.', 'zh': '核16参数停止目标梯度、EMA、精确/Euler教师偏差、epsilon边界和先验不匹配；零配对损失不代表正确分布。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012e-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==87
    browser=json.loads((PENDING/'figure-evidence-012e/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012e/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012e'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Eleven numeric/geometry tests and36 responsive cases passed; twelve final Chinese-mobile/English-desktop screenshots actually inspected. Mobile-title and cost-axis corrections preserved. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG；11数值/几何与36响应式组合通过，实看12张最终中文手机/英文桌面图。手机标题及成本轴纠错保留；完整页面验收另记。'}],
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
    assert len(rows)==15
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
    (stage/'scripts').mkdir();(stage/'tests').mkdir()
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-generation-paths-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_generation_path_figures.py',ROOT/'tests/test_generation_path_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012e.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==99
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and fifteen deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
