"""One-time 012f registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('clip', 'multimodal-fusion', 'vision-language-models', 'text-to-image', 'image-editing-models', 'controlnet')
METHODS={'clip': 'Single AI author checked ICML2021 sections2.2-2.3/Figure3 and fixed OpenAI normalization/logit-scale code. Six paired equations and four explained exercises; original nine-parameter two-tower training, all gradients, joint permutation, normalized tangent gradients, duplicate-pair loss and candidate-dependent probabilities. Synthetic geometry, not natural-image accuracy or calibrated truth.', 'multimodal-fusion': 'Single AI author checked TFN section4.2/Figure4 and Ngiam2011 selected availability/shared-representation discussion. Six paired equations and four explained exercises; original balanced product regression, tensor dimensions, missingness, broken alignment and covariance-aware fusion with independent closed-form/grid checks. A linear-concatenation failure is not a limitation of all nonlinear fusion.', 'vision-language-models': 'Single AI author checked BLIP2 sections3.1-3.3 and LLaVA v1 sections4.1-4.2 plus fixed bridge/masking code. Six paired equations and four explained exercises; original four-parameter bridge with frozen positional pooling and binary heads, all gradients, three attention masks, ignored targets and enumerated mean-pooling information bound. No LLM or Q-Former training.', 'text-to-image': 'Single AI author checked DALL-E2021 selected section2/2.1/2.2 and best-of512 caption; reused the unchanged LDM v2 source and previously read method sections. Seven paired equations and four explained exercises; original eight-image exact autoregressive oracle, chain rule, impossible prefixes, seeded sampling, pixel-marginal failure and independently enumerated candidate selection. Three labels are not natural-language understanding or neural image training.', 'image-editing-models': 'Single AI author checked SDEdit v1/v2 selected method and v2 Algorithm1, IP2P v1 section3 and fixed author guidance/mask code. Seven paired equations and four explained exercises; original Gaussian posterior moments, positive variance steps, Euler variance convergence, zero-noise infinite KL, post-compositing mask and two-scale guidance. Printed SDEdit variance-order inconsistency explicitly distinguished from the algorithm; no perceptual realism benchmark.', 'controlnet': 'Single AI author checked ControlNet v1 selected section3.1-3.2/equations1-8 and fixed cldm.py freeze/residual code. Seven paired equations and four explained exercises; original sixteen-parameter two-channel block, all gradients, identity initialization, gate sequence, frozen base, balanced-batch cancellation and zero-hint versus disabled branch. No U-Net reproduction or universal nonzero-first-gradient claim.'}
CHECKS={'clip': [{'en': 'Single AI author checked ICML2021 sections2.2-2.3/Figure3 and fixed OpenAI normalization/logit-scale code. Six paired equations and four explained exercises; original nine-parameter two-tower training, all gradients, joint permutation, normalized tangent gradients, duplicate-pair loss and candidate-dependent probabilities. Synthetic geometry, not natural-image accuracy or calibrated truth.', 'zh': '核9参数差分、归一化切向梯度、双向交叉熵、重复配对和候选集概率；合成留出几何不代表自然图像性能或校准。'}], 'multimodal-fusion': [{'en': 'Single AI author checked TFN section4.2/Figure4 and Ngiam2011 selected availability/shared-representation discussion. Six paired equations and four explained exercises; original balanced product regression, tensor dimensions, missingness, broken alignment and covariance-aware fusion with independent closed-form/grid checks. A linear-concatenation failure is not a limitation of all nonlinear fusion.', 'zh': '核平衡乘积回归、张量维数、缺失/错配及相关传感器最优方差；线性拼接反例不能推广到所有非线性融合。'}], 'vision-language-models': [{'en': 'Single AI author checked BLIP2 sections3.1-3.3 and LLaVA v1 sections4.1-4.2 plus fixed bridge/masking code. Six paired equations and four explained exercises; original four-parameter bridge with frozen positional pooling and binary heads, all gradients, three attention masks, ignored targets and enumerated mean-pooling information bound. No LLM or Q-Former training.', 'zh': '核4参数差分、冻结二元头、三种注意力遮罩、忽略标签及枚举得到的均值池化信息上界；不是LLM训练。'}], 'text-to-image': [{'en': 'Single AI author checked DALL-E2021 selected section2/2.1/2.2 and best-of512 caption; reused the unchanged LDM v2 source and previously read method sections. Seven paired equations and four explained exercises; original eight-image exact autoregressive oracle, chain rule, impossible prefixes, seeded sampling, pixel-marginal failure and independently enumerated candidate selection. Three labels are not natural-language understanding or neural image training.', 'zh': '核八图精确分布、链式概率、不可达前缀、采样、独立像素失败及择优预算；三标签查表不是自然语言模型。'}], 'image-editing-models': [{'en': 'Single AI author checked SDEdit v1/v2 selected method and v2 Algorithm1, IP2P v1 section3 and fixed author guidance/mask code. Seven paired equations and four explained exercises; original Gaussian posterior moments, positive variance steps, Euler variance convergence, zero-noise infinite KL, post-compositing mask and two-scale guidance. Printed SDEdit variance-order inconsistency explicitly distinguished from the algorithm; no perceptual realism benchmark.', 'zh': '核Gaussian精确后验、正方差步长、Euler误差、零噪声无限KL、后合成掩码与双引导；注明SDEdit印刷式和算法差异。'}], 'controlnet': [{'en': 'Single AI author checked ControlNet v1 selected section3.1-3.2/equations1-8 and fixed cldm.py freeze/residual code. Seven paired equations and four explained exercises; original sixteen-parameter two-channel block, all gradients, identity initialization, gate sequence, frozen base, balanced-batch cancellation and zero-hint versus disabled branch. No U-Net reproduction or universal nonzero-first-gradient claim.', 'zh': '核16参数差分、零投影梯度开启、冻结底座、整批抵消和零提示不等于禁用；不复现U-Net或承诺首步必非零。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012f-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==92
    browser=json.loads((PENDING/'figure-evidence-012f/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012f/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012f'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Thirteen numeric/geometry tests and36 responsive cases passed; twelve final Chinese-mobile/English-desktop screenshots actually inspected. English spacing correction and initial test-mixin discovery error preserved. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG；13数值/几何与36响应式组合通过，实看12张最终中文手机/英文桌面图。英文空格修正和初始测试混入发现错误保留；完整页面验收另记。'}],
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
    assert len(rows)==17 and len(seen)==18 and reused=={'generation-ldm-v2'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-multimodal-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_multimodal_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_multimodal_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012f.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==104
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and seventeen new sources; reused one unchanged existing source; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
