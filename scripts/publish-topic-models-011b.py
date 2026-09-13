"""One-time 011b registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('topic-models', 'latent-dirichlet-allocation')
METHODS={'topic-models': 'Single AI author checked seven paired equations and four explained exercises against scoped Hofmann aspect/EM/fold-in, Blei LDA construction and named-author Chang intrusion tasks. Complete ordinary pLSA differs from source TEM. Independent assignment enumeration,12/13 responsibility,109/156 updated mixture, expected counts, empty/unused rows, row permutations, KL identity, zero probability and perplexity overflow checked. Five synthetic target tokens are separate from observed fold-in; perplexity5.017873 vs6.621123 is not a corpus or human-interpretability result.', 'latent-dirichlet-allocation': 'Single AI author checked eight paired equations and four explained exercises against scoped Blei2003 construction and visually inspected Griffiths/Steyvers integrated Gibbs/label-switching footnote. Distinguishes fixed word matrix from Bayesian word prior. Independent Polya urn and all tiny assignment ratios check collapsed joint; single-site detailed balance and sweep stationarity verified. Cached sampler matches recomputed counts. Remove-token9/11 vs incorrect25/28,256-state exact prediction,70 retained states and label-swap .82 vs .5 checked. Joint trace need not increase; finite error .014450 does not establish general mixing, topic semantics or a corpus benchmark.'}
CHECKS={'topic-models': [{'en': 'Single AI author checked seven paired equations and four explained exercises against scoped Hofmann aspect/EM/fold-in, Blei LDA construction and named-author Chang intrusion tasks. Complete ordinary pLSA differs from source TEM. Independent assignment enumeration,12/13 responsibility,109/156 updated mixture, expected counts, empty/unused rows, row permutations, KL identity, zero probability and perplexity overflow checked. Five synthetic target tokens are separate from observed fold-in; perplexity5.017873 vs6.621123 is not a corpus or human-interpretability result.', 'zh': '单AI作者核对七组公式和四解释习题，引用限定Hofmann模型/EM/fold-in、Blei构造和具名Chang干扰任务。完整普通pLSA与原TEM区分；枚举核责任12/13、更新109/156、期望计数、空/未用行、置换、KL恒等、零概率与困惑度溢出。五个合成目标词与观察fold-in分开，5.017873对6.621123不冒充语料或人类解释成绩。'}], 'latent-dirichlet-allocation': [{'en': 'Single AI author checked eight paired equations and four explained exercises against scoped Blei2003 construction and visually inspected Griffiths/Steyvers integrated Gibbs/label-switching footnote. Distinguishes fixed word matrix from Bayesian word prior. Independent Polya urn and all tiny assignment ratios check collapsed joint; single-site detailed balance and sweep stationarity verified. Cached sampler matches recomputed counts. Remove-token9/11 vs incorrect25/28,256-state exact prediction,70 retained states and label-swap .82 vs .5 checked. Joint trace need not increase; finite error .014450 does not establish general mixing, topic semantics or a corpus benchmark.', 'zh': '单AI作者核八组公式和四解释习题，引用限定Blei2003及实际查看的Griffiths/Steyvers积分Gibbs与标签交换脚注。区分固定词矩阵和词先验。独立Polya urn、全部小分配比、单点细致平衡和整次扫描平稳性核验；缓存采样匹配重建计数。正确9/11对错误25/28、256状态精确预测、70保留状态、标签交换.82对.5均核对。采样轨迹无需单调；.014450有限误差不证明一般混合、语义或语料成绩。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-011b.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figures-011b/browser.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==12 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011b/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011b'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-12',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(module.demo());new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':'intermediate','objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/nlp'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-12','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. Eight numeric/encoding checks and12 isolated language/width cases with four fallback fonts passed; four actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；八项数值/编码检查、12组语言/宽度及四字体检查通过，AI作者实际查看四张截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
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
    assert len(rows)==4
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-topic-model-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_topic_model_figures.py',ROOT/'tests/test_topic_model_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011b.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==57
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered two topics and four deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
