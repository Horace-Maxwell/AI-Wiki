"""One-time 011h registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('speech-recognition', 'hmm-speech', 'ctc', 'rnnt', 'whisper')
METHODS={'speech-recognition': 'Single AI author checked the ASR system/scoring distinction, audio and split contracts, non-AI baselines, unit versus pinned NIST SCTK edit costs, Unicode scoring units, empty references, micro/macro ranking and negation consequences against scoped SCTK documentation and Whisper paper/card sections. Six paired equations, four explained exercises and an original bounded text scorer; no measured speech recognition, human cost or RTF result.', 'hmm-speech': 'Single AI author checked explicit final exit in a continuous single-Gaussian left-to-right HMM, forward/backward and Viterbi conventions, enumerated ten paths, posterior flow, bounded EM, geometric duration and change of feature units against scoped Rabiner1989 pages259/262/267 and pinned Kaldi topology documentation. Six paired equations and four explained exercises. Synthetic scalar acoustics, not Kaldi compatibility, GMM training or word recognition.', 'ctc': 'Single AI author checked repetition-before-blank collapse, minimum frames for repeated labels, log-space forward/backward, a backward convention excluding current emission, target-conditioned posterior and finite-difference logit gradients against scoped CTC2006 equations and PyTorch2.6 interface notes. Six paired equations and four explained exercises. Exact short-path enumeration, greedy counterexample and free-logit optimization; no acoustic encoder, library reduction or TIMIT replication.', 'rnnt': 'Single AI author checked the original2012 additive joiner and bidirectional acoustic encoder, separate time/output axes, final blank, stars-and-bars alignment count, log-space lattice, edge posteriors and occupancy-weighted gradients against the v1 paper and torchaudio2.6 interface. Six paired equations and four explained exercises. Supplied vectors only, not a trained recurrent predictor or streaming guarantee; DP complexity includes empty targets.', 'whisper': 'Single AI author checked scoped ICML2023 architecture, weak supervision, multitask prefixes and long-form policies alongside pinned2026-08-31 audio.py/transcribe.py/tokenizer.py/model-card sections. Distinguished paper scale wording, actual log-Mel floors, version/month and conflicting card statistics, strict retry/skip equality and conditional prompt reset. Six paired equations and four explained exercises. Original supplied-Mel and diagnostic calculations, not STFT, BPE, model weights, corpus accuracy or latency replication.'}
CHECKS={'speech-recognition': [{'en': 'Checked micro1/11 versus2/11 and macro0.5 versus0.1, WER above1, empty-reference insertions, character/word differences, alternative edit costs and lost negation.', 'zh': '检查micro的1/11与2/11、macro的0.5与0.1排名反转，WER超过1、空参考插入、字/词差异、两套编辑成本及否定丢失。'}], 'hmm-speech': [{'en': 'Checked continuous density above1, explicit-exit two-frame hand calculation, ten-path marginal/posterior agreement, EM increases, unit-transform likelihood shift and geometric mean2.5.', 'zh': '检查密度大于1、含退出的两帧手算、十路径边缘/后验一致、EM上升、单位变换的似然变化及几何时长均值2.5。'}], 'ctc': [{'en': 'Checked blank/repeat order, impossible two-frame aa, mass1/8 with three frames, greedy empty0.16 versus target-a0.4025, posterior normalization and central-difference gradients.', 'zh': '检查blank/重复次序、两帧aa不可行、三帧质量1/8、greedy空串0.16与目标a的0.4025、后验归一和中心差分梯度。'}], 'rnnt': [{'en': 'Checked terminal blank, repeated labels on one frame, uniform1/27 and1/16 probabilities, path enumeration, T/U edge-count identities and logit/joiner derivatives.', 'zh': '检查末blank、单帧重复标签、均匀1/27与1/16概率、路径枚举、T/U边计数恒等式及logit/joiner导数。'}], 'whisper': [{'en': 'Checked supplied-power features[-0.5,0,1,1.5], silence−1.5, prefix semantics, frame/time geometry, exact−1 skip/retry difference, skipped-segment reset exclusion and exhausted fallback.', 'zh': '检查给定功率特征[-0.5,0,1,1.5]、静音−1.5、前缀语义、帧/时间几何、恰在−1的skip/retry差异、跳过不重置及回退耗尽。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-011h-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==101
    browser=json.loads((PENDING/'figure-evidence-011h/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011h/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011h'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-13',reviewMethod=METHODS[topic],reviewRecord=topic)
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
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/audio'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-13','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. The five-topic group passed eleven numeric/encoding checks and 30 isolated language/width cases with four fallback fonts; ten actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；本组十一项数值/编码检查、30组语言/宽度及四字体检查通过，AI作者实际查看十张截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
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
    assert len(rows)==12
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-speech-recognition-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_speech_recognition_figures.py',ROOT/'tests/test_speech_recognition_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011h.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==111
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered five topics and twelve deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
