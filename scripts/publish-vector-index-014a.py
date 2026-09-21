"""One-time 014a registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all five teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('late-interaction', 'ann-search', 'hnsw', 'product-quantization')
METHODS={'late-interaction': 'Single AI author. Viewed physical PDF4–5, sections3.1–3.5 and opening3.6: token encoders, query augmentation, normalization, MaxSim and offline storage. No model or benchmark reproduction. Viewed physical PDF2–3: joint BERT comparison, tied encoders, pooling and three objectives; did not reproduce benchmarks. 6 paired equations and four explained exercises. Checked MaxSim against explicit nested sums, pooling collision, query/document duplication, asymmetry, real masks and extreme normalization; authored vectors only.', 'ann-search': 'Single AI author. Viewed physical PDF2/6: exact squared-L2, IVFADC coarse/fine quantizers, candidate lists and PQ lookup tables; no GPU kernels or speed claims reproduced. Read HAL cover: journal2011, archive deposit2013-05-22. Viewed physical PDF3/4/5/6/8: Lloyd conditions, product codebook, ADC/SDC, Euclidean error bound and inverted lists. No benchmark reproduction. 5 paired equations and four explained exercises. Checked trained coarse centroids, all-cell exactness, nested-pool recall, filtering order, metric mismatch and empty/duplicate cases; no compression or latency claim.', 'hnsw': 'Single AI author. Viewed physical PDF4/5/7: algorithms1–5, level sampling, neighbor heuristic, construction/search parameters and conditional complexity discussion. v1 PDF5 separately compared; implementation follows v4 with declared limits. Read opening25 lines and init_index/set_ef/knn_query excerpts; build versus query controls and filtering behavior. License first8 lines identify Apache2.0; no upstream code copied or run. 6 paired equations and four explained exercises. Checked real incremental hierarchy, layer membership and degrees, diversified neighbor selection, complete small graph against exhaustive search, duplicate ties and query distance calls.', 'product-quantization': 'Single AI author. Read HAL cover: journal2011, archive deposit2013-05-22. Viewed physical PDF3/4/5/6/8: Lloyd conditions, product codebook, ADC/SDC, Euclidean error bound and inverted lists. No benchmark reproduction. Viewed physical PDF2/6: exact squared-L2, IVFADC coarse/fine quantizers, candidate lists and PQ lookup tables; no GPU kernels or speed claims reproduced. 6 paired equations and four explained exercises. Checked hand ADC/SDC, lookup against reconstruction, nonincreasing Lloyd distortion, additive block error, Euclidean bound and actual uint8/codebook bytes; ADC validation cannot decode the database.'}
CHECKS={'late-interaction': [{'en': 'Checked MaxSim against explicit nested sums, pooling collision, query/document duplication, asymmetry, real masks and extreme normalization; authored vectors only.', 'zh': 'MaxSim与显式循环对照，核池化碰撞、两侧重复、非对称、真实掩码及极值归一；仅设定向量。'}], 'ann-search': [{'en': 'Checked trained coarse centroids, all-cell exactness, nested-pool recall, filtering order, metric mismatch and empty/duplicate cases; no compression or latency claim.', 'zh': '核训练粗中心、全分区精确性、嵌套候选召回、过滤顺序、度量错配、空与重复情况；无压缩或延迟声称。'}], 'hnsw': [{'en': 'Checked real incremental hierarchy, layer membership and degrees, diversified neighbor selection, complete small graph against exhaustive search, duplicate ties and query distance calls.', 'zh': '核真实增量层级、成员及出度、多样邻居、完整小图对照穷举、重复同分及查询距离调用。'}], 'product-quantization': [{'en': 'Checked hand ADC/SDC, lookup against reconstruction, nonincreasing Lloyd distortion, additive block error, Euclidean bound and actual uint8/codebook bytes; ADC validation cannot decode the database.', 'zh': '核手算ADC/SDC、查表对照重建、Lloyd失真非增、子块误差可加、欧氏界及实际uint8/码本字节；ADC校验不得解码全库。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014a-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==53
    browser=json.loads((PENDING/'figure-evidence-014a/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014a/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014a'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;9 numeric/geometry tests and24 responsive cases passed. Eight selected final captures directly viewed. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，9数值/几何与24响应式组合通过；实看8张最终图，完整页面验收另记。'}],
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
    assert len(rows)==5 and len(seen)==6 and reused=={'sbert-first-2019'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_vector_index_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_vector_index_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014a.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==61
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and five new sources; one existing source reused; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
