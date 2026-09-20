"""One-time 013b registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,contextlib,io,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-013'
TOPICS=('context-windows', 'long-context', 'kv-cache', 'multiquery-attention', 'grouped-query-attention', 'flash-attention')
METHODS={'context-windows': 'Single AI author read Transformer-XL sections3.1–3.2/opening3.3 and Lost in the Middle PDF2–3. Six paired equations and four explained exercises; original whitespace-token budget planner, exact-fit boundaries, reorder evidence counterexample and local-mask counts. Capacity, direct access and effective use distinguished. No service token-limit or learned-model performance claim.', 'long-context': 'Single AI author read Lost in the Middle Figure1/section2.1/PDF2–3 and Transformer-XL recurrence. Six paired equations and four explained exercises. Controlled unique-key fixtures, complete position sweep, full/edge/exact-retrieval baselines, missing/ambiguous key behavior and exact accuracy formula. Edge bias intentionally programmed, not an LLM replication or universal failure law.', 'kv-cache': 'Single AI author read Shazeer v1 incremental attention and PagedAttention v1 PDF3–4/sections2.1–3.1. Six paired equations and four explained exercises. Original two-layer causal attention checked against every full prefix, future invariance, exact logical bytes, eviction and recomputed-suffix counterexample. Engineering article; no GPU allocator, paging kernel or throughput reproduction.', 'multiquery-attention': 'Single AI author read Shazeer v1 sections2.4/3–3.1/PDF4–6 and GQA PDF1–2. Six paired equations and four explained exercises. Original shared-KV computation verified by scalar loops and expanded tied-parameter reference, distinct query weights, first-token equality and cache dimensions. Not arbitrary MHA checkpoint equivalence or trained-model benchmark.', 'grouped-query-attention': 'Single AI author read GQA sections2–3.1/PDF1–2 and Shazeer MQA. Six paired equations and four explained exercises. Exact head mapping, GQA endpoints, mean-pooling stationary condition and special tied-projection equivalence checked; random conversion errors measured with zero uptraining. Authors extra5% condition is not a general adaptation guarantee.', 'flash-attention': 'Single AI author visually read FlashAttention v1 PDF4–6/sections2.2–3.2/Algorithm1/Theorems1–2; reused exact Attention-v5 source. Seven paired equations and four explained exercises. Online m/l/u recurrence, dense/blocked equivalence, causal/random/full masks, partial tiles, extreme scores and 39/7 oracle verified. Stored masks/traces preclude whole-program linear-memory claim; no CUDA timing or backward replication.'}
CHECKS={'context-windows': [{'en': 'Single AI author read Transformer-XL sections3.1–3.2/opening3.3 and Lost in the Middle PDF2–3. Six paired equations and four explained exercises; original whitespace-token budget planner, exact-fit boundaries, reorder evidence counterexample and local-mask counts. Capacity, direct access and effective use distinguished. No service token-limit or learned-model performance claim.', 'zh': '核输入/输出预算、真实分词与教学空白词元区别、装入证据与回答正确分离；可见矩阵只表示单层直接访问。'}], 'long-context': [{'en': 'Single AI author read Lost in the Middle Figure1/section2.1/PDF2–3 and Transformer-XL recurrence. Six paired equations and four explained exercises. Controlled unique-key fixtures, complete position sweep, full/edge/exact-retrieval baselines, missing/ambiguous key behavior and exact accuracy formula. Edge bias intentionally programmed, not an LLM replication or universal failure law.', 'zh': '核长度与位置分开控制、1/.5/1/3及最差位置、唯一键和无歧义目标；两端偏置为手写规则，不伪装真实LLM曲线。'}], 'kv-cache': [{'en': 'Single AI author read Shazeer v1 incremental attention and PagedAttention v1 PDF3–4/sections2.1–3.1. Six paired equations and four explained exercises. Original two-layer causal attention checked against every full prefix, future invariance, exact logical bytes, eviction and recomputed-suffix counterexample. Engineering article; no GPU allocator, paging kernel or throughput reproduction.', 'zh': '核两层因果归纳、逐前缀与未来不变、42/12投影组合、2GiB/512MiB逻辑容量、淘汰与后缀重算差别；保留engineering类型。'}], 'multiquery-attention': [{'en': 'Single AI author read Shazeer v1 sections2.4/3–3.1/PDF4–6 and GQA PDF1–2. Six paired equations and four explained exercises. Original shared-KV computation verified by scalar loops and expanded tied-parameter reference, distinct query weights, first-token equality and cache dimensions. Not arbitrary MHA checkpoint equivalence or trained-model benchmark.', 'zh': '核共享KV的轴、独立标量循环、不同查询产生不同分布、首位置相同及20/80标量；等价仅限绑定参数参照。'}], 'grouped-query-attention': [{'en': 'Single AI author read GQA sections2–3.1/PDF1–2 and Shazeer MQA. Six paired equations and four explained exercises. Exact head mapping, GQA endpoints, mean-pooling stationary condition and special tied-projection equivalence checked; random conversion errors measured with zero uptraining. Authors extra5% condition is not a general adaptation guarantee.', 'zh': '核0/0/1/1映射、G=1/H端点、均值最小二乘与非零输出误差；未继续训练，不能从参数距离推断语言质量。'}], 'flash-attention': [{'en': 'Single AI author visually read FlashAttention v1 PDF4–6/sections2.2–3.2/Algorithm1/Theorems1–2; reused exact Attention-v5 source. Seven paired equations and four explained exercises. Online m/l/u recurrence, dense/blocked equivalence, causal/random/full masks, partial tiles, extreme scores and 39/7 oracle verified. Stored masks/traces preclude whole-program linear-memory claim; no CUDA timing or backward replication.', 'zh': '核在线最大值/分母/分子尺度、39/7及极端分数、部分/全空mask约定；IO界与二次算术区分，诊断轨迹不当作线性内存证据。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-013b-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==72
    browser=json.loads((PENDING/'figure-evidence-013b/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-013b/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-013b'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']==('engineering' if topic=='kv-cache' else 'concept') and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
        output=io.StringIO()
        with contextlib.redirect_stdout(output):module.main()
        assert snapshot['programSHA256']==sha(code.encode()) and same(json.loads(output.getvalue()),snapshot['result'])
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(snapshot['result']);new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/generative'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-20','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':SOURCE_LOCATORS.get(topic,{}).get(s['id'],s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;12 numeric/geometry tests and36 responsive cases passed. Twelve final Chinese-mobile/English-desktop screenshots all directly inspected after revisions. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，12数值/几何与36响应式组合通过；修订后12张最终中文手机/英文桌面图全部直接查看，完整文章页面另行验收。'}],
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
    assert len(rows)==6 and len(seen)==7 and reused=={'attention-original-v5'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-context-attention-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_context_attention_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_context_attention_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-013b.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==84
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and six new sources; reused one unchanged object; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
