"""One-time 012a registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('pixelcnn', 'variational-autoencoders', 'elbo', 'reparameterization')
METHODS={'pixelcnn': 'Single AI author checked scoped PixelRNN2016 masks, Conditional PixelCNN v2 gates/blind spots and fixed PixelCNN++ stack code. Nine paired equations and four explained exercises; original binary two-layer model, all61 stored gradients,64-state normalization and causal flips. Not RGB, gated or PixelCNN++ replication.', 'variational-autoencoders': 'Single AI author checked AEVB v11 method sections, Rezende v1 Gaussian transforms and fixed PyTorch VAE code. Nine paired equations and four explained exercises; six-parameter Gaussian VAE with exact quadratic quadrature, full gradients, true marginal/posterior and a sampled-bound counterexample. No image benchmark replication.', 'elbo': 'Single AI author checked AEVB v11 posterior-KL identity and estimator sections plus Rezende v1 bound opening. Ten paired equations and four explained exercises; exact discrete and Gaussian gaps, support restrictions, impossible events and finite-sample bound violations. Fixed-q derivative conditions stated.', 'reparameterization': 'Single AI author checked AEVB v11 location-scale construction and Rezende v1 coordinate transforms. Nine paired equations and four explained exercises; exact Gaussian gradient means/variances, constant and same-batch baselines, common-noise differences and Bernoulli threshold failure. No universal variance advantage claimed.'}
CHECKS={'pixelcnn': [{'en': 'Verified all61 stored gradients including26 masked slots, independent scalar convolutions,64-state target/model normalization, exhaustive single-bit causal flips,400-step population training and the(3,4) blind spot from(4,1).', 'zh': '核验61存储梯度含26被掩槽、独立标量卷积、64状态目标/模型归一化、穷举逐位因果翻转、400步总体训练及从(4,1)看不到(3,4)的盲区。'}], 'variational-autoencoders': [{'en': 'Verified all6 parameter gradients for exact two-node integration and fixed Gaussian noise, independent analytic objective, posterior KL identity,1200 updates, mean scaling and sampled negative ELBO below true NLL.', 'zh': '核验双节点精确积分与固定正态噪声下全部6参数梯度、独立解析目标、后验KL恒等式、1200次更新、均值尺度及采样负ELBO低于真实NLL的反例。'}], 'elbo': [{'en': 'Verified hand-computed discrete bounds and zero/missing support,24-point Gaussian integration, posterior-gap parameter grids, sample-average counterexamples and variance-mismatch exercise answers.', 'zh': '核验离散界手算、零/缺失支持、24点高斯积分、后验差距参数网格、采样均值反例和方差不匹配习题答案。'}], 'reparameterization': [{'en': 'Verified Gaussian polynomial moments against16-point quadrature, path/score/constant-baseline means and variances, common-noise differences, and exhaustive Bernoulli same-batch baseline bias of one half.', 'zh': '核验高斯多项式矩与16点积分、路径/得分/常数基线均值和方差、共同噪声差分及穷举Bernoulli同批基线缩为一半的偏差。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012a-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==103
    browser=json.loads((PENDING/'figure-evidence-012a/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012a/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012a'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-13',reviewMethod=METHODS[topic],reviewRecord=topic)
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
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-13','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs per topic bind the exact bilingual MDX. The four-topic group passed15 numeric/geometry checks and24 isolated language/width cases with four fallback fonts; eight representative screenshots were actually inspected. VAE heading changed from draw to estimate; original figures preserved, data unchanged. Literal-prose AST checked before freezing. Full article-page acceptance is separate; no independent human review.', 'zh': '每题四张计算SVG绑定真实双语MDX；四题组15项数值/几何和24组语言/宽度及四字体检查通过，实际查看8张代表截图。VAE标题draw改estimate，原图保留、数据不变。冻结前检查普通正文AST；完整文章页面验收另记，不称独立人工审校。'}],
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
    assert len(rows)==6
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-variational-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_variational_figures.py',ROOT/'tests/test_variational_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012a.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==111
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and six deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
