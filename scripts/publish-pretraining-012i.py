"""One-time 012i registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-012'
TOPICS=('encoder-decoder-llm', 'bert', 'gpt', 't5', 'pretraining-objectives', 'next-token-prediction', 'masked-language-modeling')
METHODS={'encoder-decoder-llm': 'Single AI author checked BART2.1 and T5 architecture comparison3.2.1, including source/target visibility. Six paired equations and four explained exercises; three-parameter cross-attention readout, all gradient finite differences, conditional normalization and source swaps. Identity encoder and fixed positional retrieval template; direct lookup already solves the task, not a full Transformer.', 'bert': 'Single AI author checked BERT3.1 and5.1/Table5 plus previously read RoBERTa4.2. Six paired equations and four explained exercises distinguish selected labels,80/10/10 corruption, unchanged random outcomes and NSP sampling labels. Bernoulli toy selection is not the original generator rounding; two-topic Bayes accuracy0.75 is not BERT performance.', 'gpt': 'Single AI author checked original GPT3.1-3.3/4.1, GPT2 task conditioning and GPT3 conference section2 definitions. Six paired equations and four explained exercises; scalar logistic pretraining/adaptation and separate fixed-rule Bayes conditioning. Gradient checks and exact posterior81/82; not GPT internal inference or a controlled performance comparison of prompting versus tuning.', 't5': 'Single AI author additionally read T5 text interface2.4, training3.1.2, objective3.1.4, span3.3.4 and final recipe3.7; BART2.2 provides a different reconstruction target. Six paired equations and four explained exercises; exact sentinel transform/inverse, all32 five-token mask subsets and token budgets excluding EOS. Supplied spans, not T5 random sampling or neural training.', 'pretraining-objectives': 'Single AI author compared specified GPT/BERT/T5 objective definitions. Six paired equations and four explained exercises independently derive conditional-entropy plus KL, noisy-parity chain rule and conditional mutual information. Eight-state exact enumeration, positive probabilities and independent-noise control; losses use different visible evidence and do not rank trained models.', 'next-token-prediction': 'Single AI author checked original GPT causal objective and T5 teacher forcing/packing description. Six paired equations and four explained exercises; BOS/EOS labels, independent-document mask, add-one bigram counts, token/document averaging and finite-sequence probability mass with termination. Not T5 packing code or a language benchmark; removed edges are not observed prediction errors.', 'masked-language-modeling': 'Single AI author checked BERT corruption definition and ACL2020 MLM scoring PLL/sections2.1-2.3. Six paired equations and four explained exercises; compatible two-piece conditional oracle, overlapping-product mass148/99, changed joint after normalization, PPPL units and candidate reranking. Independent-control table and invalid inputs checked; no BERT model execution or fluency benchmark.'}
CHECKS={'encoder-decoder-llm': [{'en': 'Single AI author checked BART2.1 and T5 architecture comparison3.2.1, including source/target visibility. Six paired equations and four explained exercises; three-parameter cross-attention readout, all gradient finite differences, conditional normalization and source swaps. Identity encoder and fixed positional retrieval template; direct lookup already solves the task, not a full Transformer.', 'zh': '核独立源/目标可见性、TxS交叉注意力、移位与padding；三标量差分和源交换，固定模板已给请求位置，非完整Transformer。'}], 'bert': [{'en': 'Single AI author checked BERT3.1 and5.1/Table5 plus previously read RoBERTa4.2. Six paired equations and four explained exercises distinguish selected labels,80/10/10 corruption, unchanged random outcomes and NSP sampling labels. Bernoulli toy selection is not the original generator rounding; two-topic Bayes accuracy0.75 is not BERT performance.', 'zh': '核选中/输入破坏/原标签分离，V10不变.11、显式mask总体.12；随机负例不是语义负例，NSP .75只是toy。'}], 'gpt': [{'en': 'Single AI author checked original GPT3.1-3.3/4.1, GPT2 task conditioning and GPT3 conference section2 definitions. Six paired equations and four explained exercises; scalar logistic pretraining/adaptation and separate fixed-rule Bayes conditioning. Gradient checks and exact posterior81/82; not GPT internal inference or a controlled performance comparison of prompting versus tuning.', 'zh': '核负对数最小化符号、w趋±log9、微调与固定Bayes两机制分开；81/82后验仍含观测噪声，不断言GPT内部算法。'}], 't5': [{'en': 'Single AI author additionally read T5 text interface2.4, training3.1.2, objective3.1.4, span3.3.4 and final recipe3.7; BART2.2 provides a different reconstruction target. Six paired equations and four explained exercises; exact sentinel transform/inverse, all32 five-token mask subsets and token budgets excluding EOS. Supplied spans, not T5 random sampling or neural training.', 'zh': '核哨兵顺序及逆变换、所有32选择子集、500/75/25预算450/101；长度不含EOS，iid基线与最终15%均长3分开。'}], 'pretraining-objectives': [{'en': 'Single AI author compared specified GPT/BERT/T5 objective definitions. Six paired equations and four explained exercises independently derive conditional-entropy plus KL, noisy-parity chain rule and conditional mutual information. Eight-state exact enumeration, positive probabilities and independent-noise control; losses use different visible evidence and do not rank trained models.', 'zh': '核含噪XOR、条件熵+KL、链式法则及条件互信息；不同信息/单位的loss不能排名BERT/GPT/T5。'}], 'next-token-prediction': [{'en': 'Single AI author checked original GPT causal objective and T5 teacher forcing/packing description. Six paired equations and four explained exercises; BOS/EOS labels, independent-document mask, add-one bigram counts, token/document averaging and finite-sequence probability mass with termination. Not T5 packing code or a language benchmark; removed edges are not observed prediction errors.', 'zh': '核BOS输入/EOS输出、文档分块mask、token/doc分母、EOS几何终止与空生成串；bigram只是基线。'}], 'masked-language-modeling': [{'en': 'Single AI author checked BERT corruption definition and ACL2020 MLM scoring PLL/sections2.1-2.3. Six paired equations and four explained exercises; compatible two-piece conditional oracle, overlapping-product mass148/99, changed joint after normalization, PPPL units and candidate reranking. Independent-control table and invalid inputs checked; no BERT model execution or fluency benchmark.', 'zh': '核PLL逐位置条件与wholemask边缘差异、相容也未必归一、归一不恢复joint、PPPL分母平方关系和候选覆盖限制。'}]}
SOURCE_LOCATORS={'encoder-decoder-llm': {'positions-t5-jmlr2020': 'Identical historical Source object preserved; additional current reading: 3.2.1 and PDF16 architecture figure. Scope recorded in source-evidence-012i.md; no benchmark reproduction.'}, 'bert': {'contextual-bert-2019-scoped': 'Identical historical Source object preserved; additionally read section3.1 selection/corruption and NSP. Section5.1/Table5 and PDF8 visually checked; qualitative attribution only. No BERT training or benchmark claims.'}, 'gpt': {}, 't5': {'positions-t5-jmlr2020': 'Identical historical Source object preserved; additional current reading: 2.4,3.1.2,3.1.4,3.3.4 and opening3.7; PDF13/16/24 viewed. Scope recorded in source-evidence-012i.md; no benchmark reproduction.'}, 'pretraining-objectives': {'positions-t5-jmlr2020': 'Identical historical Source object preserved; additional current reading: 3.1.4 target factorization and3.3.4 span construction; PDF13/24 viewed. Scope recorded in source-evidence-012i.md; no benchmark reproduction.', 'contextual-bert-2019-scoped': 'Identical historical Source object preserved; additionally read section3.1 selection/corruption and NSP. No BERT training or benchmark claims.'}, 'next-token-prediction': {'positions-t5-jmlr2020': 'Identical historical Source object preserved; additional current reading: 3.1.2 teacher forcing and packing; only packing description, not implementation. Scope recorded in source-evidence-012i.md; no benchmark reproduction.'}, 'masked-language-modeling': {'contextual-bert-2019-scoped': 'Identical historical Source object preserved; additionally read section3.1 selection/corruption and NSP. No BERT training or benchmark claims.'}}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-012i-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==85
    browser=json.loads((PENDING/'figure-evidence-012i/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==42 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-012i/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-012i'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic. Fifteen numeric/geometry tests and42 responsive cases passed; fourteen final Chinese-mobile/English-desktop screenshots actually inspected. Initial English mobile-heading clipping and corrections preserved. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG；15数值/几何与42响应式组合通过，实看14张最终中文手机/英文桌面图。初版英文手机标题越界与修正保留；完整页面验收另记。'}],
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
    assert len(rows)==4 and len(seen)==8 and reused=={'contextual-bert-2019-scoped','positions-t5-jmlr2020','architectures-roberta-v1','architectures-gpt2-report2019'}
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_pretraining_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_pretraining_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-012i.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==99
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered seven topics and four new sources; reused four unchanged existing sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
