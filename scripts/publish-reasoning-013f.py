"""One-time 013f registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('chain-of-thought', 'self-consistency', 'tree-of-thoughts', 'test-time-compute', 'process-supervision', 'verifiable-rewards')
METHODS={'chain-of-thought': 'Single AI author. Viewed PDF2, sections2/3.1: intermediate explanations, input-rationale-answer demonstrations, eight exemplars and shuffled order; caveat about characterizing internal computation. No language model reproduced. Read section3, viewed PDF3/4: thought decomposition, sample/propose generation, value/vote evaluation, bounded BFS and DFS/backtracking. Teaching generator/evaluator are explicit rules, not LM replicas. Seven paired equations and four explained exercises. Authored joint probabilities, greedy versus joint MAP versus answer marginal, and correct-final/valid-step distinction verified. No claim that generated words expose all internal computation.', 'self-consistency': 'Single AI author. Read section2 and viewed PDF2/3: sampled paths, plurality on parsed answers, first-encountered tie rule and distinction from likelihood-weighted voting. Version1 results are not replaced by later abstracts. Viewed PDF2, sections2/3.1: intermediate explanations, input-rationale-answer demonstrations, eight exemplars and shuffled order; caveat about characterizing internal computation. No language model reproduced. Seven paired equations and four explained exercises. Exact multinomial enumeration checked against all ordered five-draw sequences, first-encounter tie convention, correlated-shock limit and seeded simulation. Wrong-mode amplification and numeric answer normalization explicit.', 'tree-of-thoughts': 'Single AI author. Read section3, viewed PDF3/4: thought decomposition, sample/propose generation, value/vote evaluation, bounded BFS and DFS/backtracking. Teaching generator/evaluator are explicit rules, not LM replicas. Viewed PDF5/6/7, sections3.1/3.2,4,5.1/5.2: budget allocation, oracle/model-predicted difficulty, excluded difficulty-estimation cost, two-fold selection, rollout value targets and aggregation/search. No scaling benchmark replicated. Seven paired equations and four explained exercises. Exact Fraction search, card conservation, zero division, beam losses, DFS solution and frontier bounds checked. Generated-successor counts differ from unique DFS visits; no LM experiment.', 'test-time-compute': 'Single AI author. Viewed PDF5/6/7, sections3.1/3.2,4,5.1/5.2: budget allocation, oracle/model-predicted difficulty, excluded difficulty-estimation cost, two-fold selection, rollout value targets and aggregation/search. No scaling benchmark replicated. Read section2 and viewed PDF2/3: sampled paths, plurality on parsed answers, first-encountered tie rule and distinction from likelihood-weighted voting. Version1 results are not replaced by later abstracts. Seven paired equations and four explained exercises. Budget dynamic programming verified by exhaustive allocations under known probabilities and a perfect selector. Probing costs, reversed estimates and damaging revisions retained; not a measured LLM scaling law.', 'process-supervision': 'Single AI author. Read sections2/2.1 text, viewed PDF4/5/6 sections2.3–2.6: fixed generator, positive/negative/neutral labels, first-error censoring, final-answer false positives and product PRM score. No human dataset or GPT-4 reproduction. Viewed PDF5/6/7, sections3.1/3.2,4,5.1/5.2: budget allocation, oracle/model-predicted difficulty, excluded difficulty-estimation cost, two-fold selection, rollout value targets and aggregation/search. No scaling benchmark replicated. Seven paired equations and four explained exercises. First-error labels retained, later steps censored; exact 72/144/108 counts, gradients and stationarity checked. Arithmetic residuals are oracle features, not learned reasoning; product scores not automatically calibrated.', 'verifiable-rewards': 'Single AI author. Viewed PDF5/6/11 sections2.1,2.2.1–2.2.3,2.3.4: R1-Zero versus R1, GRPO group normalization, rule-based accuracy/format rewards, and general-data preference rewards in full R1. No model training or benchmark replicated. Read sections2/2.1 text, viewed PDF4/5/6 sections2.3–2.6: fixed generator, positive/negative/neutral labels, first-error censoring, final-answer false positives and product PRM score. No human dataset or GPT-4 reproduction. Seven paired equations and four explained exercises. Bounded non-executing AST interpreter checks exact value and card multiset. Weak shortcuts, all-logit gradients, finite-step oracle gaps and zero group variance checked. Finite policy example does not implement GRPO/PPO.'}
CHECKS={'chain-of-thought': [{'en': 'Authored joint probabilities, greedy versus joint MAP versus answer marginal, and correct-final/valid-step distinction verified. No claim that generated words expose all internal computation.', 'zh': '核原创联合概率、贪心与联合MAP及答案边缘差异，分清答案正确与步骤有效；不声称生成文字揭示全部内部计算。'}], 'self-consistency': [{'en': 'Exact multinomial enumeration checked against all ordered five-draw sequences, first-encounter tie convention, correlated-shock limit and seeded simulation. Wrong-mode amplification and numeric answer normalization explicit.', 'zh': '多项精确枚举与五次抽样全部有序结果对照；首次出现平票、相关冲击极限和固定种子模拟核验，明示错误众数与数值答案归一。'}], 'tree-of-thoughts': [{'en': 'Exact Fraction search, card conservation, zero division, beam losses, DFS solution and frontier bounds checked. Generated-successor counts differ from unique DFS visits; no LM experiment.', 'zh': '核精确分数搜索、用牌守恒、零除、窄束失败、DFS解及前沿界；生成后继数与DFS独特访问数不同，未运行语言模型。'}], 'test-time-compute': [{'en': 'Budget dynamic programming verified by exhaustive allocations under known probabilities and a perfect selector. Probing costs, reversed estimates and damaging revisions retained; not a measured LLM scaling law.', 'zh': '已知概率和完美选择器条件下，预算动态规划与穷举核对；计入探测、误估与有害修订，不冒充语言模型实测缩放律。'}], 'process-supervision': [{'en': 'First-error labels retained, later steps censored; exact 72/144/108 counts, gradients and stationarity checked. Arithmetic residuals are oracle features, not learned reasoning; product scores not automatically calibrated.', 'zh': '首错有标签、后续截断；核72解144步108保留及梯度和驻点。算术残差是真值特征而非学会推理；乘积分数不自动校准。'}], 'verifiable-rewards': [{'en': 'Bounded non-executing AST interpreter checks exact value and card multiset. Weak shortcuts, all-logit gradients, finite-step oracle gaps and zero group variance checked. Finite policy example does not implement GRPO/PPO.', 'zh': '有界且不执行候选代码的AST解释器核精确值及牌多重集；弱检验捷径、全梯度、有限步差距和组零方差均核；有限策略例子不是GRPO/PPO实现。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013f-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==77
    browser=json.loads((PENDING/'figure-evidence-013f/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013f/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013f'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;11 numeric/geometry tests and36 responsive cases passed. Twelve selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，11数值/几何与36响应式组合通过；实看12张最终图，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-reasoning-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_reasoning_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_reasoning_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013f.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==89
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and six new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
