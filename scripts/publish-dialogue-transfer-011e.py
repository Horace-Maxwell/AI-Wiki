"""One-time 011e registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('dialogue-systems', 'semantic-parsing', 'multilingual-nlp', 'low-resource-languages')
METHODS={'dialogue-systems': 'Single AI author checked supplied-observation belief filtering and finite query planning against scoped Young equations and TRADE metric definitions. Six paired equations and four explained exercises: row transition, evidence denominator, terminal offer/handoff reward, finite-horizon recursion, two-slot joint accuracy and O(M^h N^2) for M>=2 with separate M=1 cost. Independently verified 0.644 query value using handoff after conflicting evidence. This is not ASR, NLU or a deployed dialogue system.', 'semantic-parsing': 'Single AI author checked a controlled grammar and typed execution against scoped Liang answer marginalization and Dong neural semantic parsing context. Six paired equations and four explained exercises: program normalization, denotation marginal likelihood, expected-feature gradient, finite differences, spurious constants and program versus answer MAP. A and B are both training worlds after fitting; this is not DCS or neural parsing reproduction.', 'multilingual-nlp': 'Single AI author checked row-vector orthogonal mapping against scoped Artetxe definitions and XLM-R sampling description. Six paired equations and four explained exercises: SVD objective expansion and trace bound, unrestricted determinant, rank deficiency with two maps, positive sheared-space residual, sampling probabilities and micro/macro aggregation. Constructed vectors and held-out seed labels are not a language benchmark; no centering or full XLM-R reproduction.', 'low-resource-languages': 'Single AI author checked resource/community boundaries against scoped Joshi and Nekoto sections. Six paired equations and four explained exercises independently derive Beta posterior mean/variance, subset expectation, per-group and aggregate scores, and negative transfer under a wrong supplied prior. Enumerated 1070 subsets per method; the invented groups and fixed test are not real-language confidence intervals or community claims.'}
CHECKS={'dialogue-systems': [{'en': 'Current complete MDX program verified on independent Bayes arithmetic, impossible observations, row transitions, bounded planning, deterministic tie behavior, discount boundaries and metrics. Conditional independence and supplied observations are explicit; original erroneous 90% test expectation is preserved.', 'zh': '真实完整MDX程序检验贝叶斯手算、不可能观察、行转移、有界规划、确定性并列、折扣边界和指标。写明条件独立及观察给定；原九成信念测试预期错误留档。'}], 'semantic-parsing': [{'en': 'Typed bool/int distinctions, finite grammar limits, operator precedence, spurious-answer supervision, independent feature-gradient differences and answer marginalization checked. Initial exact floating-probability comparison and later zero-loss assertion corrections preserved; programs unchanged.', 'zh': '检查布尔与整数类型区分、有限语法限制、运算优先级、伪程序答案监督、独立特征梯度差分与答案边缘化。原概率精确比较及后续零损失断言修正保留，程序不改。'}], 'multilingual-nlp': [{'en': 'Six paired equations include the explicit trace bound; pre-clarification draft preserved. Orthogonality, determinant freedom, rank-one nonuniqueness, disjoint seed/test labels, positive-count sampling and equal-language aggregation independently checked.', 'zh': '六组双语公式包括显式迹上界推导，补充前稿保留。独立检查正交性、行列式自由、秩一不唯一、种子与测试标签分离、正计数采样及语言等权汇总。'}], 'low-resource-languages': [{'en': 'All bounded label subsets and exact Beta examples checked. One label gives scratch micro/macro .65/.625 and transfer .8/.5; contrary evidence changes variance .03→.06→.0495. Strong wrong prior leaves rare accuracy zero even with all 12 labels; source/community discussion remains separate.', 'zh': '检验全部有界标签子集及精确Beta例子。单标签从头学习微/宏分数.65/.625，迁移.8/.5；相反证据使方差.03→.06→.0495。强错误先验在全部12标签后仍让稀少群体准确率为零；来源与社区讨论另行说明。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-011e-figures.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==81
    browser=json.loads((PENDING/'figures-011e/browser-final.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011e/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011e'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']==('engineering' if topic=='dialogue-systems' else 'concept') and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
        assets=sorted((ROOT/'public/examples/nlp'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-13','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. The four-topic group passed nine numeric/encoding checks and 24 isolated language/width cases with four fallback fonts; eight actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；本组九项数值/编码检查、24组语言/宽度及四字体检查通过，AI作者实际查看八张截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-dialogue-transfer-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_dialogue_transfer_figures.py',ROOT/'tests/test_dialogue_transfer_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011e.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==89
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and twelve deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
