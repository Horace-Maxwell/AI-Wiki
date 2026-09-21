"""One-time 013h registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('llm-hallucinations', 'llm-calibration', 'llm-distillation', 'model-merging', 'reasoning-evaluation', 'llm-limitations')
METHODS={'llm-hallucinations': 'Single AI author. Viewed PDF4/6, sections2.1/3.2: truthfulness, informativeness and human evaluation; PDF12 viewed incidentally as references. Viewed PDF3/4: sampling consistency, BERTScore/MQAG and the first-version 65-paragraph study; no benchmark reproduced. 4 paired equations and four explained exercises. Truth, document support and sample agreement separated; 1/2/1/1 detection counts, undefined abstention metrics and authored evidence checked.', 'llm-calibration': 'Single AI author. Viewed PDF10/11/13/14: P(True), P(IK), temperature and task/format dependence. Viewed PDF2/3: verbal confidence, label probes and inverse temperature; v1 ECE uses squared bin error, unlike our explicitly named L1 ECE. 6 paired equations and four explained exercises. Binary answer event, convex inverse-temperature fitting, endpoints, stable ranking, bin cancellation and distribution shift checked; explicit L1 ECE differs from cited squared convention.', 'llm-distillation': 'Single AI author. New reading: viewed PDF2/3, temperature-softened targets and T squared gradient compensation. Existing Source object preserved. Viewed PDF3/4: reverse KL, sampling/gradient approximations; retain original v1 title. Printed length-normalization denominator not implemented. 6 paired equations and four explained exercises. Exact four-state forward/reverse KL and analytic gradients checked against finite differences; capacity restriction and symmetric stationary failure explicit. No MiniLLM reproduction.', 'model-merging': 'Single AI author. Viewed PDF3: shared pretrained initialization, uniform/greedy/learned soups and validation-based selection. Viewed PDF2: task vectors relative to a common initialization; validation scale and empirical scope. Viewed PDF5: trim, sign of summed updates and disjoint mean; preserve original v1 title. 5 paired equations and four explained exercises. Permutation collapse, independent quadratic identity, TIES magnitude sign election, nonzero denominator, ties and zero-sum convention checked.', 'reasoning-evaluation': 'Single AI author. Viewed PDF3: human-written math tasks and natural-language solutions; first-version rounded split counts. Viewed PDF5/10: constrained template variants and irrelevant clauses; results do not prove universal inability to reason. Viewed PDF5/29/31: scenario/metric coverage, calibration, local invariance and robustness; title/authors also read from page1 text. 4 paired equations and four explained exercises. All small arithmetic combinations, answer-changing variants, equal totals/different slices, paired outcomes and correlated-template scope checked. Rule programs are not LLMs.', 'llm-limitations': 'Single AI author. New reading: viewed PDF33, contamination-analysis limitations and opening of section5 historical model limitations. Existing Source object preserved. Viewed PDF5/29/31: scenario/metric coverage, calibration, local invariance and robustness; title/authors also read from page1 text. 4 paired equations and four explained exercises. Eight-world Bayes ceiling independently checked by enumerating decision rules; conditional entropy, field loss, perfect-oracle scope and prior reversal checked.'}
CHECKS={'llm-hallucinations': [{'en': 'Truth, document support and sample agreement separated; 1/2/1/1 detection counts, undefined abstention metrics and authored evidence checked.', 'zh': '核真实/文档支持/样本一致性、1/2/1/1检测计数、拒答空分母及原创证据。'}], 'llm-calibration': [{'en': 'Binary answer event, convex inverse-temperature fitting, endpoints, stable ranking, bin cancellation and distribution shift checked; explicit L1 ECE differs from cited squared convention.', 'zh': '核二元答案事件、凸逆温度拟合、端点、排序、分箱抵消及分布变化；L1 ECE与来源平方约定分开。'}], 'llm-distillation': [{'en': 'Exact four-state forward/reverse KL and analytic gradients checked against finite differences; capacity restriction and symmetric stationary failure explicit. No MiniLLM reproduction.', 'zh': '四状态正反KL及解析梯度与有限差分核对；明确容量限制及对称驻点失败，不冒充MiniLLM复现。'}], 'model-merging': [{'en': 'Permutation collapse, independent quadratic identity, TIES magnitude sign election, nonzero denominator, ties and zero-sum convention checked.', 'zh': '核置换退化、独立二次恒等式、TIES按幅度和选符号、非零分母、平局及零和约定。'}], 'reasoning-evaluation': [{'en': 'All small arithmetic combinations, answer-changing variants, equal totals/different slices, paired outcomes and correlated-template scope checked. Rule programs are not LLMs.', 'zh': '核全部小算术组合、答案变化、同分异错、配对结果及相关模板范围；规则程序不冒充LLM。'}], 'llm-limitations': [{'en': 'Eight-world Bayes ceiling independently checked by enumerating decision rules; conditional entropy, field loss, perfect-oracle scope and prior reversal checked.', 'zh': '独立枚举决策规则核八世界Bayes上限；核条件熵、字段丢失、完美oracle范围及先验反转。'}]}
SOURCE_LOCATORS={'llm-hallucinations': {}, 'llm-calibration': {}, 'llm-distillation': {'distilling-knowledge-2015-v1': 'New reading: viewed PDF2/3, temperature-softened targets and T squared gradient compensation. Existing Source object preserved.'}, 'model-merging': {}, 'reasoning-evaluation': {}, 'llm-limitations': {'brown-gpt3-2020-v4': 'New reading: viewed PDF33, contamination-analysis limitations and opening of section5 historical model limitations. Existing Source object preserved.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013h-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==77
    browser=json.loads((PENDING/'figure-evidence-013h/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013h/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013h'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind'] in ('concept','engineering') and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
    assert len(rows)==11 and len(seen)==13 and reused=={'brown-gpt3-2020-v4','distilling-knowledge-2015-v1'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-reliability-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_reliability_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_reliability_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013h.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==89
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and eleven new sources; two existing objects reused; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
