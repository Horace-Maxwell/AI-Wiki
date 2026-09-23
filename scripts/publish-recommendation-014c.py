"""One-time 014c registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('recommendation-systems', 'collaborative-filtering', 'matrix-factorization-recsys', 'implicit-feedback', 'content-based-recommendation', 'factorization-machines')
METHODS={'recommendation-systems': 'Single AI author. Scoped reading: Physical PDF 1 identity, 2–4 methods text; viewed page 4 equations. Observed ratings, biases, SGD/ALS. No benchmark reproduction. Physical PDF 1 identity and 2–3, 5–7, 10–12, 16 text: item features, profiles, linear regression, Rocchio and limits. Figures not visually reviewed. README lines 33–43 read: data, modeling, offline evaluation, selection and operation. Repository not executed; not an independent performance audit. 4 paired equations and four explained exercises. Checked temporal availability, eligibility, candidate ceiling, counts 2 versus leaky14, cold-user fallback and three rule-based lists. Authored labels, no trained ranker or online gain.', 'collaborative-filtering': 'Single AI author. Scoped reading: Viewed physical PDF 1, 4–5 because text extraction was garbled; identity, co-rated adjusted cosine, weighted prediction and precomputed neighborhoods. Physical PDF 1 identity, 2–4 methods text; viewed page 4 equations. Observed ratings, biases, SGD/ALS. No benchmark reproduction. 5 paired equations and four explained exercises. Checked co-rated adjusted cosine by an independent scalar loop, support shrinkage, positive weights, convex prediction, missing versus zero, constant denominators and fallback. Disclosed neighborhood variant.', 'matrix-factorization-recsys': 'Single AI author. Scoped reading: Physical PDF 1 identity, 2–4 methods text; viewed page 4 equations. Observed ratings, biases, SGD/ALS. No benchmark reproduction. Physical PDF 1 identity, 2 and 4 methods text, final 5500 characters of page 3; viewed page 4. Preference/confidence, all-pair objective and ALS. 6 paired equations and four explained exercises. Checked exact biased ALS blocks, normal equations, global-once penalty, monotonic objective, empty rows/columns and rotation invariance;164/88 synthetic split, fixed hyperparameters.', 'implicit-feedback': 'Single AI author. Scoped reading: Physical PDF 1 identity, 2 and 4 methods text, final 5500 characters of page 3; viewed page 4. Preference/confidence, all-pair objective and ALS. Physical PDF 1 identity, 2–4 methods text; viewed page 4 equations. Observed ratings, biases, SGD/ALS. No benchmark reproduction. 6 paired equations and four explained exercises. Checked all-pair confidence ALS against independently constructed dense equations, unobserved loss5.2, confidence hand values1/2 and5/6, cold user and consumed-item exclusion. No click-probability claim.', 'content-based-recommendation': 'Single AI author. Scoped reading: Physical PDF 1 identity and 2–3, 5–7, 10–12, 16 text: item features, profiles, linear regression, Rocchio and limits. Figures not visually reviewed. Physical PDF 1 identity, 2–4 methods text; viewed page 4 equations. Observed ratings, biases, SGD/ALS. No benchmark reproduction. 5 paired equations and four explained exercises. Checked ridge profile, unpenalized intercept, exact feature contributions, hand solution, identical metadata ties, negative score and zero features. No held-out quality or causal interpretation.', 'factorization-machines': 'Single AI author. Scoped reading: Physical PDF 1 identity, 2–3 full method text; viewed page 3 equations. Degree-two model, linear computation identity and derivative; no benchmark reproduction. Physical PDF 1 identity, 3 and 7 text: sparse feature indices and learning/initialization options. No upstream code executed or copied. 6 paired equations and four explained exercises. Checked degree-two identity by explicit pair loops, every parameter by finite differences, zero-factor stagnation, two-hot MF equivalence and actual batch training;32/8 FM-generated synthetic split.'}
CHECKS={'recommendation-systems': [{'en': 'Checked temporal availability, eligibility, candidate ceiling, counts 2 versus leaky14, cold-user fallback and three rule-based lists. Authored labels, no trained ranker or online gain.', 'zh': '核时间可用性、资格、候选上限、2次与泄漏14次、冷用户回退和三份规则列表；设定标签，无训练排序器或线上收益。'}], 'collaborative-filtering': [{'en': 'Checked co-rated adjusted cosine by an independent scalar loop, support shrinkage, positive weights, convex prediction, missing versus zero, constant denominators and fallback. Disclosed neighborhood variant.', 'zh': '用独立标量循环核共同评分调整余弦；核支持收缩、正权、凸组合、缺失与零、常数分母和回退；明示邻域变体。'}], 'matrix-factorization-recsys': [{'en': 'Checked exact biased ALS blocks, normal equations, global-once penalty, monotonic objective, empty rows/columns and rotation invariance;164/88 synthetic split, fixed hyperparameters.', 'zh': '核带偏置ALS精确分块、正规方程、全局一次惩罚、单调目标、空行列与旋转不变；164/88合成划分，超参数固定。'}], 'implicit-feedback': [{'en': 'Checked all-pair confidence ALS against independently constructed dense equations, unobserved loss5.2, confidence hand values1/2 and5/6, cold user and consumed-item exclusion. No click-probability claim.', 'zh': '全对置信ALS与独立稠密方程比对；核未观察损失5.2、置信手算1/2及5/6、冷用户和已消费排除；不称点击概率。'}], 'content-based-recommendation': [{'en': 'Checked ridge profile, unpenalized intercept, exact feature contributions, hand solution, identical metadata ties, negative score and zero features. No held-out quality or causal interpretation.', 'zh': '核岭画像、不惩罚截距、精确特征贡献、手算、同属性并列、负分与零特征；无留出质量或因果解释声称。'}], 'factorization-machines': [{'en': 'Checked degree-two identity by explicit pair loops, every parameter by finite differences, zero-factor stagnation, two-hot MF equivalence and actual batch training;32/8 FM-generated synthetic split.', 'zh': '用显式配对核二阶恒等式，逐参数有限差分；核零因子停滞、双独热MF等价及真实整批训练；32/8为FM生成的合成划分。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014c-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==82
    browser=json.loads((PENDING/'figure-evidence-014c/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014c/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014c'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;11 numeric/geometry tests and36 responsive cases passed. Twelve selected captures visually checked;11 current images match previously viewed bytes and the revised matrix-factorization image was viewed again. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，11数值/几何与36响应式组合通过；12张选定图已实看，其中11张当前图与已看图字节相同，修订后的矩阵分解图已重看，完整页面验收另记。'}],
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
    assert len(rows)==7 and len(seen)==7 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-recommendation-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_recommendation_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_recommendation_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014c.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==94
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and seven new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
