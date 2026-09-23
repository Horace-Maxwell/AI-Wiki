"""One-time 014b registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all seven teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('vector-databases', 'chunking', 'query-expansion', 'rag', 'rag-evaluation', 'graph-rag', 'retrieval-feedback')
METHODS={'vector-databases': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Physical PDF 1 identity and 3–4 system design: entities, filtering, mutable segments, storage and snapshot statement. Text read; benchmarks not reproduced. Viewed physical PDF2/6: exact squared-L2, IVFADC coarse/fine quantizers, candidate lists and PQ lookup tables; no GPU kernels or speed claims reproduced. 5 paired equations and four explained exercises. Executed persistence, snapshot, upsert/delete, eligibility, SQL parameter data and incompatible-space rejection. Tenant filter is not authentication; no ANN or distributed claim.', 'chunking': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Read PDF 1 identity and 3: self-contained propositions, passage/sentence/proposition units, distillation construction; no reported accuracy reproduced. Viewed physical PDF3–4: independent encoders, dot product, loss and negatives. Read PDF5 hybrid-score paragraph; v1 author list differs from final proceedings. 5 paired equations and four explained exercises. Checked original character spans, full and budgeted containment, overlap storage, duplicates, parent recovery and whitespace-token limits.', 'query-expansion': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Viewed physical PDF43/48/78/133/134/158/159/193; read PDF38/44/49/155/189/192 text. Inverted/positional indexes, Boolean merge, variable bytes, lexical vectors and evaluation; not a whole-book review. Read PDF 1 identity, 3–4 method/setup; viewed PDF 4. Use equation 7 averaging generated-document embeddings; generated text is not evidence. No model/API run. 5 paired equations and four explained exercises. Checked hand cosine, exact synthetic drift, zero-weight identity, pseudo-feedback normalization and unknown vocabulary. No HyDE model run. Additional IIR2009 reading: physical219 equation9.3 and clipping,221 centroid assumptions,223 separate-collection evaluation,224 pseudo/implicit feedback,226 and227 text below figure global vocabulary expansion. Existing Source preserved.', 'rag': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Read PDF 1 identity, 2 methods opening, 3 methods and 4 training/decoding; viewed PDF 3 equations. No BART/DPR training or benchmark reproduction. Viewed physical PDF3–4: independent encoders, dot product, loss and negatives. Read PDF5 hybrid-score paragraph; v1 author list differs from final proceedings. 6 paired equations and four explained exercises. Trained a finite document-conditioned generator; checked finite-difference gradient, normalization, one-token equivalence, hand marginalization and swapped retrieval priors. No text encoder, autoregression or retriever training.', 'rag-evaluation': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Read PDF 1 identity and 3: faithfulness statement extraction/verification, answer relevance and context relevance introduction. No judge calls or score reproduction. Read PDF 1 identity, 3–4: synthetic positives/negatives, three classifiers, annotated validation set and PPI correction. No trained judges or PPI reproduction. 5 paired equations and four explained exercises. Checked finite independent truth/support labels, stale and unsupported answers, wrong citations, abstention and Wilson endpoints. The interval is not applied to designed cases. No LLM judge or PPI reproduction.', 'graph-rag': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Read PDF 1 identity and 3–5 pipeline: extraction, entity summaries, Leiden hierarchy, community summaries and map/reduce answers. No extraction model or benchmark reproduction. Read PDF 1 identity, 2 methods opening, 3 methods and 4 training/decoding; viewed PDF 3 equations. No BART/DPR training or benchmark reproduction. 5 paired equations and four explained exercises. Enumerated all203 six-node partitions; checked modularity17/38, relabel invariance, local/global sources and preserved bridge. Authored graph, no Leiden or LLM extraction.', 'retrieval-feedback': 'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): Viewed physical PDF43/48/78/133/134/158/159/193; read PDF38/44/49/155/189/192 text. Inverted/positional indexes, Boolean merge, variable bytes, lexical vectors and evaluation; not a whole-book review. Read PDF 1 identity and 2–3: query/document distributions, KL ranking, interpolated feedback and fixed-background mixture EM. Viewed PDF 3 equations; no retrieval benchmark reproduction. 6 paired equations and four explained exercises. Checked Rocchio by hand, held-out query drift, fixed-background EM monotonicity, one-step responsibilities and zero-count/zero-noise limit. Preserved the reproduced NaN failure and repair. Additional IIR2009 reading: physical219 equation9.3 and clipping,221 centroid assumptions,223 separate-collection evaluation,224 pseudo/implicit feedback,226 and227 text below figure global vocabulary expansion. Existing Source preserved.'}
CHECKS={'vector-databases': [{'en': 'Executed persistence, snapshot, upsert/delete, eligibility, SQL parameter data and incompatible-space rejection. Tenant filter is not authentication; no ANN or distributed claim.', 'zh': '执行持久化、备份、更新/删除、合格过滤、SQL参数及不兼容空间拒绝；租户过滤不冒称认证，无ANN或分布式声称。'}], 'chunking': [{'en': 'Checked original character spans, full and budgeted containment, overlap storage, duplicates, parent recovery and whitespace-token limits.', 'zh': '核原文字符范围、全量和预算内包含、重叠存储、重复、父级恢复与空白词限制。'}], 'query-expansion': [{'en': 'Checked hand cosine, exact synthetic drift, zero-weight identity, pseudo-feedback normalization and unknown vocabulary. No HyDE model run.', 'zh': '核手算余弦、合成漂移、零权恒等、伪反馈归一及未知词；未运行HyDE模型。'}], 'rag': [{'en': 'Trained a finite document-conditioned generator; checked finite-difference gradient, normalization, one-token equivalence, hand marginalization and swapped retrieval priors. No text encoder, autoregression or retriever training.', 'zh': '真实训练有限文档条件生成器；核有限差分、归一、单词元等价、手算边际化和交换检索先验；无文本编码、自回归或检索器训练。'}], 'rag-evaluation': [{'en': 'Checked finite independent truth/support labels, stale and unsupported answers, wrong citations, abstention and Wilson endpoints. The interval is not applied to designed cases. No LLM judge or PPI reproduction.', 'zh': '核独立有限事实/支持标签、过期与无据答案、错引、拒答及Wilson端点；不把区间套到设计案例，未复现LLM裁判或PPI。'}], 'graph-rag': [{'en': 'Enumerated all203 six-node partitions; checked modularity17/38, relabel invariance, local/global sources and preserved bridge. Authored graph, no Leiden or LLM extraction.', 'zh': '穷举六节点203分区；核模块度17/38、标签置换不变、局部/全局来源及桥保全；原创图，无Leiden或LLM抽取。'}], 'retrieval-feedback': [{'en': 'Checked Rocchio by hand, held-out query drift, fixed-background EM monotonicity, one-step responsibilities and zero-count/zero-noise limit. Preserved the reproduced NaN failure and repair.', 'zh': '核手算Rocchio、留出查询漂移、固定背景EM单调、单步责任和零计数/零噪声极限；保全NaN复现与修复。'}]}
SOURCE_LOCATORS={'query-expansion': {'iir-online-april-2009': 'Additional IIR2009 reading: physical219 equation9.3 and clipping,221 centroid assumptions,223 separate-collection evaluation,224 pseudo/implicit feedback,226 and227 text below figure global vocabulary expansion. Existing Source preserved.'}, 'retrieval-feedback': {'iir-online-april-2009': 'Additional IIR2009 reading: physical219 equation9.3 and clipping,221 centroid assumptions,223 separate-collection evaluation,224 pseudo/implicit feedback,226 and227 text below figure global vocabulary expansion. Existing Source preserved.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014b-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==90
    browser=json.loads((PENDING/'figure-evidence-014b/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==42 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014b/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014b'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;12 numeric/geometry tests and42 responsive cases passed. Fourteen selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，12数值/几何与42响应式组合通过；实看14张最终图，完整页面验收另记。'}],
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
    assert len(rows)==8 and len(seen)==11 and reused=={'iir-online-april-2009','dpr-first-2020','faiss-gpu-first-2017'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-rag-systems-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_rag_system_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_rag_system_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014b.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==104
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered seven topics and eight new sources; three existing sources reused; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
