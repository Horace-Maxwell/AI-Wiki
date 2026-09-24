"""One-time 015a registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; all four teaching programs are original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('double-dqn', 'dueling-dqn', 'prioritized-replay', 'distributional-rl')
METHODS={'double-dqn': 'Single AI author. Scoped reading: Read PDF2–4: maximum bias, independent double estimators, Lemma1 and tabular update narrative. Independence and unbiased evaluation are assumptions, not properties guaranteed by delayed neural copies. No later full convergence proof or benchmark replication. Read PDF2 and4; viewed4. First preprint2015-09-22, selected v3 dated2015-12-08, metadata AAAI2016. Online selection, target evaluation and periodic copies; explicitly correlated estimators. No appendix proof, score-table audit or Atari reproduction. Selected2017-10-06v1, then under review for AAAI2018; not verified final2018 bytes. Read PDF2–3 methods: Double Q, PER, dueling mean, categorical softmax and integrated targets. Distributional Rainbow uses KL priority. No later full architecture, benchmark or ablation audit. 6 paired equations and four explained exercises. Checked online selection/target evaluation, fixed-target all106-parameter finite differences, terminal and tie handling, exact16-case independent estimator arithmetic and unequal-mean underestimation. Distinguish random table updates in2010 from delayed correlated networks. Eight matched seeds retain four failed policies and equal mean returns0.4645; no Atari or general performance claim.', 'dueling-dqn': 'Single AI author. Scoped reading: ICML2016, PMLR48:1995–2003. Read PDF2–4 and opening5500 characters of5; viewed full5. Mean aggregation Eq9, changed value semantics and remaining raw-advantage shift freedom. No later score-table or saliency-method audit, no speedup replication. Selected2017-10-06v1, then under review for AAAI2018; not verified final2018 bytes. Read PDF2–3 methods: Double Q, PER, dueling mean, categorical softmax and integrated targets. Distributional Rainbow uses KL priority. No later full architecture, benchmark or ablation audit. 6 paired equations and four explained exercises. Checked policy-weighted advantage versus arithmetic centering, value=head mean Q not max Q, remaining raw common-shift freedom, both-head shared backpropagation, all46-parameter finite differences and one-action degeneracy. Nine supplied supervised targets and1200 updates test a representation, not faster environment learning; activation storage and valid-action scope explicit.', 'prioritized-replay': 'Single AI author. Scoped reading: Read PDF3–5; viewed5. First preprint2015-11-18, selected v4 dated2016-02-25, ICLR2016. Positive priorities, proportional/rank variants and IS weights. Distinguish raw correction from max normalization; no guaranteed visit before eviction. No full appendix or Atari replication. Selected2017-10-06v1, then under review for AAAI2018; not verified final2018 bytes. Read PDF2–3 methods: Double Q, PER, dueling mean, categorical softmax and integrated targets. Distributional Rainbow uses KL priority. No later full architecture, benchmark or ablation audit. 6 paired equations and four explained exercises. Checked positive raw priority versus sampling probability, half-open sum-tree boundaries, last repeated update, atomic numeric rejection, ring overwrites and finite counts. Raw beta1 IS restores the fixed-buffer uniform gradient expectation; global-max normalization rescales it and random batch normalization needs a different argument. Explicit O(N+B log N) teaching sampler and current rather than historical maximum; no guaranteed first visit.', 'distributional-rl': 'Single AI author. Scoped reading: ICML2017, PMLR70:449–458. Read PDF2–3,4 left column,5–6; viewed6. Return distributions, fixed-policy contraction assumptions, categorical projection Eq7 and cross-entropy. Preserve exact-atom mass even when the printed Algorithm1 floor and ceiling coincide. No full proof or score audit. Selected2017-10-06v1, then under review for AAAI2018; not verified final2018 bytes. Read PDF2–3 methods: Double Q, PER, dueling mean, categorical softmax and integrated targets. Distributional Rainbow uses KL priority. No later full architecture, benchmark or ablation audit. 7 paired equations and four explained exercises. Checked return distribution versus parameter posterior, fixed-policy contraction scope versus control, categorical support/softmax, exact-atom and terminal mass, clipping and interpolation moments, cross-entropy/logit finite differences and entropy floor. Forty random projections match an independent triangular-basis oracle. Five-atom fixed-target optimization is not full C51/Atari or a neural convergence proof.'}
CHECKS={'double-dqn': [{'en': 'Checked online selection/target evaluation, fixed-target all106-parameter finite differences, terminal and tie handling, exact16-case independent estimator arithmetic and unequal-mean underestimation. Distinguish random table updates in2010 from delayed correlated networks. Eight matched seeds retain four failed policies and equal mean returns0.4645; no Atari or general performance claim.', 'zh': '核在线选择/目标评价、106参数固定目标有限差分、终止/并列、16种独立噪声及不等均值低估。区分2010随机选表与相关延迟网络；八匹配种子保留四次失败，平均回报同为0.4645，不作Atari或普遍提升主张。'}], 'dueling-dqn': [{'en': 'Checked policy-weighted advantage versus arithmetic centering, value=head mean Q not max Q, remaining raw common-shift freedom, both-head shared backpropagation, all46-parameter finite differences and one-action degeneracy. Nine supplied supervised targets and1200 updates test a representation, not faster environment learning; activation storage and valid-action scope explicit.', 'zh': '核策略加权优势/算术中心化、V等于Q均值而非最大、raw公共平移自由度、双分支共享反传、46参数有限差分及单动作退化。九个固定监督目标、1200更新只测表示，不冒充环境学习加速；写明激活空间和有效动作范围。'}], 'prioritized-replay': [{'en': 'Checked positive raw priority versus sampling probability, half-open sum-tree boundaries, last repeated update, atomic numeric rejection, ring overwrites and finite counts. Raw beta1 IS restores the fixed-buffer uniform gradient expectation; global-max normalization rescales it and random batch normalization needs a different argument. Explicit O(N+B log N) teaching sampler and current rather than historical maximum; no guaranteed first visit.', 'zh': '核正原始优先级/概率区别、求和树半开边界、重复最后值、数值原子拒绝、环形覆盖和有限计数。原始beta1校正固定缓存均匀梯度期望，全局最大归一化仅缩放，随机批归一化需另论证。教学抽样O(N+B log N)，取当前而非历史最大，不保证首次访问。'}], 'distributional-rl': [{'en': 'Checked return distribution versus parameter posterior, fixed-policy contraction scope versus control, categorical support/softmax, exact-atom and terminal mass, clipping and interpolation moments, cross-entropy/logit finite differences and entropy floor. Forty random projections match an independent triangular-basis oracle. Five-atom fixed-target optimization is not full C51/Atari or a neural convergence proof.', 'zh': '核回报分布/参数后验、固定策略收缩与控制区别、分类支持/softmax、整数原子/终止质量、截断与插值矩、交叉熵梯度及熵下界。40随机投影与独立三角基一致；五原子固定目标优化不作完整C51/Atari或神经收敛证明。'}]}
SOURCE_LOCATORS={}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015a-integrated.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==72
    browser=json.loads((PENDING/'figure-evidence-015a/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015a/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015a'/topic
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
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;14 numeric/geometry tests and24 current responsive cases passed. All eight selected current captures directly viewed. Two unchanged groups retain initial captures, two revised groups use new captures; actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，14数值/几何与24个当前响应式组合通过；八张选定当前截图均实看；两组未变图保留初次捕获，两组改图使用新捕获，实际资产及稿件SHA绑定，完整页面验收另记。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-dqn-extension-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs','check-dqn-extension-manuscript-math.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_dqn_extension_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_dqn_extension_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-015a.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==80
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and six new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
