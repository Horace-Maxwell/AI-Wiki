"""One-time 012g registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('video-generation', 'multimodal-alignment', 'generative-evaluation', 'synthetic-data-generation', 'generative-memorization', 'multihead-attention')
METHODS={'video-generation': 'Single AI author checked Video Diffusion v1 section3/opening3.1, FVD v1 section2/I3D discussion and fixed FVD preprocessing code. Six paired equations and four explained exercises; original five-cell four-frame count fits, exhaustive625 sequences, coherence masses, clip NLL and reversal scope. No video diffusion training or FVD network execution.', 'multimodal-alignment': 'Single AI author checked ImageBind selected sections3.1-3.3/frozen encoders, reused unchanged CLIP source and checked fixed modality postprocessors. Six paired equations and four explained exercises; original orthogonal Procrustes derivation, trace optimum, rotations/reflections, pairing errors and rank-deficient unseen directions. No ImageBind training or universal emergent-transfer theorem.', 'generative-evaluation': 'Single AI author checked TTUR v1 Performance Measure/equation8, PRD sections3.2-3.4/opening4 and fixed FID matrix-square-root code. Six paired equations and four explained exercises; exact finite PRD, common-component witnesses, TV duality, PSD Gaussian distance and disjoint-support moment collision. Supplied synthetic features, not image FID or metric benchmark reproduction.', 'synthetic-data-generation': 'Single AI author checked CTGAN v2 sections4.2-4.3, Self-Instruct selected sections2.1-2.3/opening3.3 and fixed sampler/filter code. Six paired equations and four explained exercises; original100-row binary joint model, conditional prior changes,4096-row generated training sets and independent10000-row target tests. Actual independent-sample accuracy0.74 retained versus0.5 population rule; no CTGAN/LLM training or privacy guarantee.', 'generative-memorization': 'Single AI author checked Secret Sharer artificial-canary setup/section4.2/opening4.3 and Diffusion Extraction v1 section4.1/opening4.2. Six paired equations and four explained exercises; original64-symbol count intervention, inclusive tie rank, exposure, hit probability, greedy counterexample and declared toy RMS near-match rates. No real secrets, neural-model attack or general privacy claim.', 'multihead-attention': 'Single AI author checked Attention v5 sections3.2.1-3.2.3, compared v1 formula and read fixed Annotated Transformer attention/head layout. Seven paired equations and four explained exercises; original64-weight two-head training, all parameter finite differences, causal masking, head/token symmetry, teacher probabilities and restricted mean-readout baseline. Synthetic teacher targets, not translation training or universal single-head inferiority.'}
CHECKS={'video-generation': [{'en': 'Single AI author checked Video Diffusion v1 section3/opening3.1, FVD v1 section2/I3D discussion and fixed FVD preprocessing code. Six paired equations and four explained exercises; original five-cell four-frame count fits, exhaustive625 sequences, coherence masses, clip NLL and reversal scope. No video diffusion training or FVD network execution.', 'zh': '核625序列穷举、.016/.25/1连贯质量、自然对数每片段NLL和方向倒放；单帧相同不代表联合相同，非FVD计算。'}], 'multimodal-alignment': [{'en': 'Single AI author checked ImageBind selected sections3.1-3.3/frozen encoders, reused unchanged CLIP source and checked fixed modality postprocessors. Six paired equations and four explained exercises; original orthogonal Procrustes derivation, trace optimum, rotations/reflections, pairing errors and rank-deficient unseen directions. No ImageBind training or universal emergent-transfer theorem.', 'zh': '核SVD迹上界、反射/旋转、共同坐标不变、错误配对及未见方向歧义；零锚点损失不是普遍迁移保证。'}], 'generative-evaluation': [{'en': 'Single AI author checked TTUR v1 Performance Measure/equation8, PRD sections3.2-3.4/opening4 and fixed FID matrix-square-root code. Six paired equations and four explained exercises; exact finite PRD, common-component witnesses, TV duality, PSD Gaussian distance and disjoint-support moment collision. Supplied synthetic features, not image FID or metric benchmark reproduction.', 'zh': '核PRD独立手算/共同分量、TV恒等、PSD平方根与矩碰撞；两个单独最大值为1不等于可达(1,1)。'}], 'synthetic-data-generation': [{'en': 'Single AI author checked CTGAN v2 sections4.2-4.3, Self-Instruct selected sections2.1-2.3/opening3.3 and fixed sampler/filter code. Six paired equations and four explained exercises; original100-row binary joint model, conditional prior changes,4096-row generated training sets and independent10000-row target tests. Actual independent-sample accuracy0.74 retained versus0.5 population rule; no CTGAN/LLM training or privacy guarantee.', 'zh': '核联合/独立/条件混合、原先验与log先验、目标留出和TV界；保留实际.74，不把有限支持100%行匹配当记忆证据。'}], 'generative-memorization': [{'en': 'Single AI author checked Secret Sharer artificial-canary setup/section4.2/opening4.3 and Diffusion Extraction v1 section4.1/opening4.2. Six paired equations and four explained exercises; original64-symbol count intervention, inclusive tie rank, exposure, hit probability, greedy counterexample and declared toy RMS near-match rates. No real secrets, neural-model attack or general privacy claim.', 'zh': '核含平局排名、空间大小、暴露度与命中概率、总体损失及贪心反例；人工指定canary，无真实个人数据或隐私保证。'}], 'multihead-attention': [{'en': 'Single AI author checked Attention v5 sections3.2.1-3.2.3, compared v1 formula and read fixed Annotated Transformer attention/head layout. Seven paired equations and four explained exercises; original64-weight two-head training, all parameter finite differences, causal masking, head/token symmetry, teacher probabilities and restricted mean-readout baseline. Synthetic teacher targets, not translation training or universal single-head inferiority.', 'zh': '核64权重全差分、各头独立softmax、输出投影、因果隔离及一致头置换；均值基线只是受限对照。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012g-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==94
    browser=json.loads((PENDING/'figure-evidence-012g/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012g/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012g'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Fifteen numeric/geometry tests and36 responsive cases passed; twelve final Chinese-mobile/English-desktop screenshots actually inspected. Initial label polish and English mobile-title clipping correction preserved. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG；15数值/几何与36响应式组合通过，实看12张最终中文手机/英文桌面图。初版文案整理和英文手机标题越界修正保留；完整页面验收另记。'}],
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
    assert len(rows)==16 and len(seen)==17 and reused=={'multimodal-clip-icml2021'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-generation-evaluation-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_generation_evaluation_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_generation_evaluation_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012g.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==106
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and sixteen new sources; reused one unchanged existing source; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
