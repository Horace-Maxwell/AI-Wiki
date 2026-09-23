"""One-time 014e registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all six teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-014'
TOPICS=('knowledge-graphs', 'rdf-sparql', 'entity-linking', 'knowledge-graph-completion', 'transe', 'knowledge-graph-embeddings')
METHODS={'knowledge-graphs': 'Single AI author. Scoped reading: Read PDF1 identity/version date, PDF2,13,25,50–51 text: inclusive definition, schema, interpretation, open/closed world, extraction and entity linking. No full-survey reading, empirical reproduction or diagram reuse. Read extracted §1.7 entailment/equivalence/inconsistency, §3/3.1 terms and triples, §3.3 literal equality and §3.4 blank-node scope. Initial web opening also showed §1.1–1.5. Teaching core is not a complete parser, datatype validator or entailment implementation. 5 paired equations and four explained exercises. Checked distinct identities, fact/source deduplication, open-world unknowns, explicit negative conflicts and all provenance pairs in a two-edge join. Application model, not RDF entailment.', 'rdf-sparql': 'Single AI author. Scoped reading: Read extracted §1.7 entailment/equivalence/inconsistency, §3/3.1 terms and triples, §3.3 literal equality and §3.4 blank-node scope. Initial web opening also showed §1.1–1.5. Teaching core is not a complete parser, datatype validator or entailment implementation. Read §2 opening/2.1–2.2, §5.2 opening/5.2.1–5.2.2 and §15.3 duplicate solution semantics; adjacent OFFSET text also read. Implements structured BGP joins and projection only, without query parsing, FILTER, OPTIONAL, ordering or entailment. 6 paired equations and four explained exercises. Checked BGP joins against an independent Cartesian reference, repeated variables, bag projection, DISTINCT, empty-pattern identity, literal-term equality and blank-node scope. No SPARQL parser or complete conformance claim.', 'entity-linking': 'Single AI author. Scoped reading: Read PDF1 identity and PDF2–3 text: given mentions, candidate retrieval/ranking, independent encoders, in-KB assumption and explicit exclusion of NIL prediction. No BERT training, speed claims or benchmark reproduction. Read PDF1 identity/version date, PDF2,13,25,50–51 text: inclusive definition, schema, interpretation, open/closed world, extraction and entity linking. No full-survey reading, empirical reproduction or diagram reuse. 6 paired equations and four explained exercises. Checked hand TF-IDF cosine, alias priors, context reversal, no-candidate cases, omitted gold entities, thresholds and abstention. Given mentions and English word tokenizer; not BLINK training or a validated NIL classifier.', 'knowledge-graph-completion': 'Single AI author. Scoped reading: Read PDF1 identity and PDF2–3/5 text; viewed PDF3. Translation, L1/L2 norm, margin loss, head-or-tail corruption, unit entity constraint and raw/filtered evaluation. Original full-pair deterministic program differs from paper sampling/validation; no benchmark reproduction. Read PDF1 identity, PDF2/4–5 text and selected inverse-relation paragraphs on PDF1/3/8. Distinguishes observed features, training inputs, candidate domains and filtered metrics. Teaching baseline has two-hop counts, not the paper’s trained one-link model. No reported benchmark replicated. 6 paired equations and four explained exercises. Checked training-only two-hop/count features, known-positive filtering, raw/filtered MRR, target retention, three tie conventions and false negatives. Synthetic tail-only baseline; no original-paper model or benchmark reproduction.', 'transe': 'Single AI author. Scoped reading: Read PDF1 identity and PDF2–3/5 text; viewed PDF3. Translation, L1/L2 norm, margin loss, head-or-tail corruption, unit entity constraint and raw/filtered evaluation. Original full-pair deterministic program differs from paper sampling/validation; no benchmark reproduction. Read PDF1 identity and PDF3–4 text; viewed PDF4. Complex conjugation, real score expansion (9–11), symmetric/antisymmetric components and model comparison table. No proof audit of universality, original benchmark reproduction or source-code reuse. 7 paired equations and four explained exercises. Checked all parameter gradients by finite differences, L2 norm rather than squared distance, shared-role accumulation, unit entity projection and the two-tail triangle bound. Full corruption-pair training with fixed steps; reported fit is training-only.', 'knowledge-graph-embeddings': 'Single AI author. Scoped reading: Read PDF1 identity/version date and PDF3–4 text; viewed PDF4. Bilinear/diagonal scoring and margin training. Tutorial instead uses explicit labeled logistic training for a symmetry counterexample. No paper benchmark or rule-mining reproduction. Read PDF1 identity and PDF3–4 text; viewed PDF4. Complex conjugation, real score expansion (9–11), symmetric/antisymmetric components and model comparison table. No proof audit of universality, original benchmark reproduction or source-code reuse. 7 paired equations and four explained exercises. Checked all DistMult/ComplEx gradients, native complex arithmetic, endpoint symmetry and imaginary antisymmetry, the ln2 lower bound, self-loop accumulation and stable logistic loss. Six authored directional labels,8/16 real parameters; no held-out or universal-expressivity proof.'}
CHECKS={'knowledge-graphs': [{'en': 'Checked distinct identities, fact/source deduplication, open-world unknowns, explicit negative conflicts and all provenance pairs in a two-edge join. Application model, not RDF entailment.', 'zh': '核不同身份、事实/来源去重、开放世界未知、显式否定冲突与两边连接的完整来源配对；应用模型，不冒称RDF蕴含。'}], 'rdf-sparql': [{'en': 'Checked BGP joins against an independent Cartesian reference, repeated variables, bag projection, DISTINCT, empty-pattern identity, literal-term equality and blank-node scope. No SPARQL parser or complete conformance claim.', 'zh': 'BGP与独立笛卡尔参照对照，核重复变量、多重集投影、DISTINCT、空模式单位解、字面量项相等及空白节点作用域；无SPARQL解析或完整符合性声明。'}], 'entity-linking': [{'en': 'Checked hand TF-IDF cosine, alias priors, context reversal, no-candidate cases, omitted gold entities, thresholds and abstention. Given mentions and English word tokenizer; not BLINK training or a validated NIL classifier.', 'zh': '手算TF-IDF余弦，核别名先验、上下文逆转、无候选、正确实体漏召回、阈值及拒绝；给定提及和英文分词，不冒称BLINK训练或已验证NIL分类器。'}], 'knowledge-graph-completion': [{'en': 'Checked training-only two-hop/count features, known-positive filtering, raw/filtered MRR, target retention, three tie conventions and false negatives. Synthetic tail-only baseline; no original-paper model or benchmark reproduction.', 'zh': '核仅训练的两跳/频次特征、已知正例过滤、原始/过滤MRR、目标保留、三种并列规约及假负例；合成尾预测基线，非原论文模型或基准复现。'}], 'transe': [{'en': 'Checked all parameter gradients by finite differences, L2 norm rather than squared distance, shared-role accumulation, unit entity projection and the two-tail triangle bound. Full corruption-pair training with fixed steps; reported fit is training-only.', 'zh': '逐参数有限差分核梯度，核L2范数而非平方、共享角色累加、单位实体投影与双尾三角界；固定步数全损坏配对训练，成绩仅训练拟合。'}], 'knowledge-graph-embeddings': [{'en': 'Checked all DistMult/ComplEx gradients, native complex arithmetic, endpoint symmetry and imaginary antisymmetry, the ln2 lower bound, self-loop accumulation and stable logistic loss. Six authored directional labels,8/16 real parameters; no held-out or universal-expressivity proof.', 'zh': '核DistMult/ComplEx全部梯度、原生复数运算、端点对称/纯虚反对称、ln2下界、自环累加和稳定逻辑损失；六个原创方向标签、8/16实参数，无留出成绩或通用表达定理证明。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-014e-integrated-objectives.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==79
    browser=json.loads((PENDING/'figure-evidence-014e/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-014e/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-014e'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;14 numeric/geometry tests and36 responsive cases passed. Twelve selected current captures visually checked: seven identical to previously viewed images and five re-viewed final captures; TransE arrow revision retained. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，14数值/几何与36响应式组合通过；12张当前选定图实看，其中7张与此前所看字节相同、5张最终图重新实看，TransE箭头修订已保全，完整页面验收另记。'}],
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
    assert len(rows)==8 and len(seen)==8 and not reused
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_knowledge_graph_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_knowledge_graph_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-014e.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==91
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and eight new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
