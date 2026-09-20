"""One-time 012h registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('causal-masking', 'positional-encoding', 'rotary-embeddings', 'relative-position', 'encoder-only-models', 'decoder-only-models')
METHODS={'causal-masking': 'Single AI author checked Attention v5 sections3.1/3.2.3 and fixed GPT-2 mask/cache code. Six paired equations and four explained exercises; original allowed-key probability calculation, shifted residual counterexample, multilayer future isolation, padding and absolute rectangular masks. No language training or real-world causality claim.', 'positional-encoding': 'Single AI author additionally read Attention v5 section3.5/PDF6, Shaw selected method sections and fixed BERT position-table code. Six paired equations and four explained exercises; sinusoidal shifts, row/column conventions, content cross terms, conditional permutation symmetry and minimum-norm readout extrapolation failure. Defined coordinates do not guarantee language generalization.', 'rotary-embeddings': 'Single AI author read RoFormer v5 sections3.1-3.2.2/3.4.3 and fixed author README pseudo-code; PDF5/8 viewed. Six paired equations and four exercises; norm and relative rotation identities, adjacent coordinate layout, absolute cache offsets and a nonmonotonic cosine counterexample. No universal score-decay theorem or extended-context benchmark.', 'relative-position': 'Single AI author read Shaw sections2.1-3.3/PDF2/3 and T5 section2.1/PDF5. Six paired equations and four explained exercises; signed key-minus-query offsets, clipping, key/value separation, query-dependent terms and scalar-bias alternative. Fixed vector tables, not T5 bucket reproduction or translation training.', 'encoder-only-models': 'Single AI author read BERT architecture/input/MLM sections, RoBERTa selected objective/input-format comparisons and fixed BERT key-padding implementation. Six paired equations and four explained exercises; two readout parameters gradient-checked, fixed-attention visibility experiment, conditional-entropy limits and incompatible use of a conditional product as a normalized joint. No full BERT training or held-out language result.', 'decoder-only-models': 'Single AI author read GPT-2 report section2/2.3 and fixed model/cache source. Seven paired equations and four explained exercises; original19-parameter causal attention decoder, all parameter finite differences, shifted soft targets, entropy floor,16-sequence probability enumeration and chunked caches. No MLP/norm or natural-language training; a Markov table already solves the synthetic task.'}
CHECKS={'causal-masking': [{'en': 'Single AI author checked Attention v5 sections3.1/3.2.3 and fixed GPT-2 mask/cache code. Six paired equations and four explained exercises; original allowed-key probability calculation, shifted residual counterexample, multilayer future isolation, padding and absolute rectangular masks. No language training or real-world causality claim.', 'zh': '核目标移位与mask独立、逐层未来隔离假设、全屏蔽报错、padding和缓存绝对位置；未移位残差仍可复制目标。'}], 'positional-encoding': [{'en': 'Single AI author additionally read Attention v5 section3.5/PDF6, Shaw selected method sections and fixed BERT position-table code. Six paired equations and four explained exercises; sinusoidal shifts, row/column conventions, content cross terms, conditional permutation symmetry and minimum-norm readout extrapolation failure. Defined coordinates do not guarantee language generalization.', 'zh': '核正弦和角/内积/范数、PE列向量与输入行、无固定mask时置换等变；四位置拟合近零但外推MSE .516251。'}], 'rotary-embeddings': [{'en': 'Single AI author read RoFormer v5 sections3.1-3.2.2/3.4.3 and fixed author README pseudo-code; PDF5/8 viewed. Six paired equations and four exercises; norm and relative rotation identities, adjacent coordinate layout, absolute cache offsets and a nonmonotonic cosine counterexample. No universal score-decay theorem or extended-context benchmark.', 'zh': '核key减query相对旋转、配对布局与缓存偏移；单对余弦可随距离上升，不扩大Abel上界为普遍单调结论。'}], 'relative-position': [{'en': 'Single AI author read Shaw sections2.1-3.3/PDF2/3 and T5 section2.1/PDF5. Six paired equations and four explained exercises; signed key-minus-query offsets, clipping, key/value separation, query-dependent terms and scalar-bias alternative. Fixed vector tables, not T5 bucket reproduction or translation training.', 'zh': '核符号/截断索引、标量11与3.5手算、value只保持当前层权重不变；不是T5分桶或所有远token分数相同。'}], 'encoder-only-models': [{'en': 'Single AI author read BERT architecture/input/MLM sections, RoBERTa selected objective/input-format comparisons and fixed BERT key-padding implementation. Six paired equations and four explained exercises; two readout parameters gradient-checked, fixed-attention visibility experiment, conditional-entropy limits and incompatible use of a conditional product as a normalized joint. No full BERT training or held-out language result.', 'zh': '核架构/目标/输入破坏/attention mask四者区别，二参数头梯度及条件熵；条件乘积质量1.64，归一后条件 .81/.82不是 .9。'}], 'decoder-only-models': [{'en': 'Single AI author read GPT-2 report section2/2.3 and fixed model/cache source. Seven paired equations and four explained exercises; original19-parameter causal attention decoder, all parameter finite differences, shifted soft targets, entropy floor,16-sequence probability enumeration and chunked caches. No MLP/norm or natural-language training; a Markov table already solves the synthetic task.', 'zh': '核19参数全差分、移位输入、固定长度归一、真实非零拟合误差和分块缓存；不宣称attention必要或完整GPT复现。'}]}
SOURCE_LOCATORS={'causal-masking': {'attention-original-v5': 'Reused identical Source object; additionally read v5 section3.1 shifted decoder inputs and section3.2.3 masking. Original cache and new reading scope recorded in source-evidence-012h.md.'}, 'positional-encoding': {'attention-original-v5': 'Reused identical Source object; additionally read v5 section3.5, including sine/cosine formula and extrapolation motivation; PDF6 actually viewed. Original source note and access date preserved.'}, 'encoder-only-models': {'contextual-bert-2019-scoped': 'Reused identical Source object and historical access date; this batch additionally read section3 architecture, input representations,3.1 and opening3.2; PDF4 actually viewed. No benchmark adoption.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012h-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==87
    browser=json.loads((PENDING/'figure-evidence-012h/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012h/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012h'/topic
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
            'sourceChecks':[{'source':s['id'],'locator':SOURCE_LOCATORS.get(topic,{}).get(s['id'],s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Fifteen numeric/geometry tests and36 responsive cases passed; twelve final Chinese-mobile/English-desktop screenshots actually inspected. Initial text-coordinate precision assertion and visual-label refinements preserved. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG；15数值/几何与36响应式组合通过，实看12张最终中文手机/英文桌面图。初版文本坐标精度断言和视觉标签修订保留；完整页面验收另记。'}],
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
    assert len(rows)==8 and len(seen)==10 and reused=={'attention-original-v5','contextual-bert-2019-scoped'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_position_models_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_position_models_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012h.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==99
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and eight new sources; reused two unchanged existing sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
