"""One-time 014d registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all five teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('two-tower-models', 'sequential-recommendation', 'ranking-objectives', 'cold-start', 'recommendation-diversity')
METHODS={'two-tower-models': 'Single AI author. Scoped reading: Read PDF 1 identity and 2–3 text; viewed page 3. Independent towers, full/batch softmax and log sampling-probability correction. No streaming sketch or YouTube benchmark reproduction. Viewed physical PDF3–4: independent encoders, dot product, loss and negatives. Read PDF5 hybrid-score paragraph; v1 author list differs from final proceedings. 7 paired equations and four explained exercises. Jointly trained two nonlinear towers; checked every weight gradient, independent scalar dot products, stale versus refreshed item cache, eligibility and separate importance-weight expectation. Training accuracy is not held-out quality.', 'sequential-recommendation': 'Single AI author. Scoped reading: Read PDF 1 identity and 3–4 text: Markov order, basket marginals, transition estimation and sparsity. Teaching code is a smoothed single-next-item suffix model, not FPMC factor training. Read PDF 1 identity and 3–4 methods text: shifted targets, positions, causal mask, FFN, residuals and shared item embeddings. No full-model reproduction or visual figure review. 6 paired equations and four explained exercises. Checked smoothed suffix counts, order0/1/2, hard backoff, session boundaries, time cutoff and unseen context.30 synthetic sessions/66 transitions; not SASRec or FPMC training.', 'ranking-objectives': 'Single AI author. Scoped reading: Read PDF 1 identity, page 3 training-set discussion and page 4 criterion; viewed page 4. Observed-versus-unobserved preference assumption and log-sigmoid. No LearnBPR or benchmark reproduction. Source material and further reading. See individual article citations for supported claims. 7 paired equations and four explained exercises. Checked point/pair/list gradients by finite differences, score-shift invariance, stable extreme logistic loss and hand NDCG. Three authored training lists; gain-target CE is an explicit teaching choice.', 'cold-start': 'Single AI author. Scoped reading: Read PDF 1 identity/date (30 July 2015), page 2 method and viewed page 2. Sum of feature embeddings, metadata availability and identity-only MF relation. CEUR URL failed; v1 used explicitly. Physical PDF 1 identity and 2–3, 5–7, 10–12, 16 text: item features, profiles, linear regression, Rocchio and limits. Figures not visually reviewed. 5 paired equations and four explained exercises. Checked four disjoint groups, training-only identity indicators, ridge normal equations, held-out-label invariance and missing attributes.27 training/37 test pairs from attribute-cross truth; linear-cross baseline, not LightFM.', 'recommendation-diversity': 'Single AI author. Scoped reading: Read PDF 1 identity and page 2 MMR definition, then viewed page 2. Explicit lambda*relevance minus (1-lambda)*redundancy; resolves parentheses ambiguity in the earlier two-page SIGIR copy. No user-study reproduction. Read PDF 1 identity and 3–4 text; viewed page 3. Original ILS is a pair sum, not normalized mean; permutation invariance and rank-fusion diversification. No benchmark or user-study reproduction. 6 paired equations and four explained exercises. Checked MMR by hand, relevance versus redundancy, pair sum/mean normalization, permutation invariance, negative similarities, candidate limits and undefined singleton metric. TIPSTER resolves earlier formula parentheses; no user-study reproduction.'}
CHECKS={'two-tower-models': [{'en': 'Jointly trained two nonlinear towers; checked every weight gradient, independent scalar dot products, stale versus refreshed item cache, eligibility and separate importance-weight expectation. Training accuracy is not held-out quality.', 'zh': '联合训练非线性双塔，核每个权重梯度、独立标量点积、旧/刷新缓存、资格与独立重要性权重期望；训练准确率不称留出质量。'}], 'sequential-recommendation': [{'en': 'Checked smoothed suffix counts, order0/1/2, hard backoff, session boundaries, time cutoff and unseen context.30 synthetic sessions/66 transitions; not SASRec or FPMC training.', 'zh': '核平滑后缀计数、零/一/二阶、硬回退、会话边界、时间截止与未见情境；30合成会话/66转移，非SASRec或FPMC训练。'}], 'ranking-objectives': [{'en': 'Checked point/pair/list gradients by finite differences, score-shift invariance, stable extreme logistic loss and hand NDCG. Three authored training lists; gain-target CE is an explicit teaching choice.', 'zh': '点/对/列表梯度有限差分，核平移不变、极端稳定逻辑损失与手算NDCG；三份设定训练列表，增益目标CE为明示教学选择。'}], 'cold-start': [{'en': 'Checked four disjoint groups, training-only identity indicators, ridge normal equations, held-out-label invariance and missing attributes.27 training/37 test pairs from attribute-cross truth; linear-cross baseline, not LightFM.', 'zh': '核四个互斥分组、仅训练身份指示、岭正规方程、留出标签不变与缺失属性；27训练/37测试来自属性交叉真值，线性交叉基线非LightFM。'}], 'recommendation-diversity': [{'en': 'Checked MMR by hand, relevance versus redundancy, pair sum/mean normalization, permutation invariance, negative similarities, candidate limits and undefined singleton metric. TIPSTER resolves earlier formula parentheses; no user-study reproduction.', 'zh': '手算MMR，核相关/冗余、配对和/均值、置换不变、负相似、候选限制和单项未定义指标；TIPSTER核清较早公式括号，不复现用户研究。'}]}
SOURCE_LOCATORS={'ranking-objectives': {'burges-ranking-overview-2010': 'Additional reading2026-09-23: physical PDF1 identity,2–3 RankNet logistic score-difference loss and gradients; viewed PDF3. Existing Source object unchanged; no LambdaMART reproduction.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014d-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==71
    browser=json.loads((PENDING/'figure-evidence-014d/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014d/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014d'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;10 numeric/geometry tests and30 responsive cases passed. Ten selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，10数值/几何与30响应式组合通过；实看10张最终选定图，完整页面验收另记。'}],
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
    assert len(rows)==7 and len(seen)==10 and reused=={'dpr-first-2020','pazzani-content-2007','burges-ranking-overview-2010'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-recommendation-advanced-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_recommendation_advanced_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_recommendation_advanced_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014d.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==81
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered five topics and seven new sources; three exact reused sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
