"""One-time 011g registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('audio-signals', 'sampling-aliasing', 'stft', 'mel-spectrograms', 'mfcc')
METHODS={'audio-signals': 'Single AI author checked finite digital-audio units, N-denominator variance/RMS identity, explicit reference-one dBFS, unsaturated quantization bounds, positive PCM endpoint saturation and real little-endian stereo WAV encoding against scoped DSP Guide chapters2/3 and SciPy1.15.3 WAV documentation. Six paired equations and four explained exercises. Synthetic arrays and byte checks, not calibrated sound pressure or listening studies.', 'sampling-aliasing': 'Single AI author checked complex-exponential sample equivalence, real-frequency folding with reflected phase, Nyquist sine/cosine boundary, finite Hamming-sinc FIR and frequency-response predictions against scoped DSP Guide3 and SciPy1.15.3 resampling documentation. Six paired equations and four explained exercises. Periodic centered factor-two example is not a full polyphase or real ADC implementation.', 'stft': 'Single AI author checked periodic Hann definition, frame/time/frequency axes, raw one-sided FFT, weighted OLA squared-window denominator with finite coverage, Parseval factors and zero-padding interpolation against scoped SciPy1.15.3 Notes and SASP. Six paired equations and four explained exercises. Internal state/even-FFT contracts explicit; no phase retrieval or library scaling compatibility claim.', 'mel-spectrograms': 'Single AI author checked HTK and librosa0.11.0 Slaney maps/inverses, triangular peak/continuous-area normalization, one-sided energy, fixed-reference logarithmic flooring and a supported three-bin null direction against scoped official documentation and formula excerpts. Six paired equations and four explained exercises. Original float64 pooling, not a complete auditory or recognition model.', 'mfcc': 'Single AI author checked natural-log flooring, orthonormal DCT-II, full inverse versus truncated projection energy, conditional gain invariance, zero-lifter inversion failure and nonzero off-diagonal covariance against scoped Slaney1998 pages29–30 and librosa0.11.0 parameters. Six paired equations and four explained exercises. Full M coefficients computed before truncation: O(M²T). No first-invention, listening or recognition claim.'}
CHECKS={'audio-signals': [{'en': 'Checked RMS/DC arithmetic, −9.030900dBFS reference, stereo cancellation, signed grid ties/endpoints, saturation and actual300-byte WAV header/interleaving.', 'zh': '检查RMS/直流算术、−9.030900dBFS参考、双通道相消、有符号码平分舍入/端点、削波及真实300字节WAV头/交织。'}], 'sampling-aliasing': [{'en': 'Checked6500/1500Hz identical samples, phase reversal, lost Nyquist sine, normalized symmetric63-tap filter, frequency-response predicted residual and causal3.875ms delay.', 'zh': '检查6500/1500Hz同样本、相位反转、Nyquist正弦消失、归一化对称63抽头滤波、频率响应预测残留及因果3.875ms延迟。'}], 'stft': [{'en': 'Checked direct4-point DFT, padded reconstruction, missing first sample, actual coverage under hop changes, weighted one-sided energy14 and unchanged old complex bins after32→128 padding.', 'zh': '检查直接4点DFT、填充重建、首点丢失、步长变化下实际覆盖、单边加权能量14及32→128补零后原复数频点不变。'}], 'mel-spectrograms': [{'en': 'Checked named-coordinate round trips/limits, continuous triangle area factor, empty discrete filters, energy20, silence−120 and distinct nonnegative spectra with equal features on supported bins.', 'zh': '检查两坐标往返/边界、连续三角面积因子、空离散滤器、能量20、静音−120及受支持频点上不同非负谱的同特征反例。'}], 'mfcc': [{'en': 'Checked orthogonality, two-band hand calculation, projection/discarded energy equality, gain-only coefficient0 conditions and floor counterexample, zero lifter and arbitrary-data covariance limits.', 'zh': '检查正交性、两带手算、投影/丢弃能量相等、增益只改第0项的条件及地板反例、零lifter和任意数据协方差边界。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-011g-figures.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==101
    browser=json.loads((PENDING/'figures-011g/browser-final.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011g/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011g'/topic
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_audio_foundations_figures.py',ROOT/'tests/test_audio_foundations_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011g.json').read_text())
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
