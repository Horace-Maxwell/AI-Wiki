"""One-time 011d registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('text-summarization', 'question-answering', 'reading-comprehension', 'natural-language-inference')
METHODS={'text-summarization': 'Single AI author checked extraction/generation, source faithfulness versus world factuality against scoped TextRank, ROUGE and Maynez definitions. Six paired equations and four explained exercises verified: Jaccard variant, normalized restart, contraction residual bound, independent star solution, greedy budget/redundancy and per-word clipped unigram overlap. Negation deletion F1 of12/13 is an original counterexample, not a benchmark result.', 'question-answering': 'Single AI author checked knowledge boundaries, non-learning lookup baseline, retrieval/reading split and scoped DrQA/unanswerable-task evidence. Six paired equations and four explained exercises verified, including mixture assumptions, TF-IDF hand case, conditional support-recall ceiling, denominator/coverage distinctions, exact source intervals and conflict abstention. The strict location grammar is original and does not reproduce DrQA or calibrated confidence.', 'reading-comprehension': 'Single AI author checked scoped SQuAD task/evaluation and plausible unsupported candidates, separately from the original legal-span/NULL output layer. Six paired equations and four explained exercises verified: partition16, independent illegal mass11/18, alternative-label marginal loss, every endpoint/NULL gradient by central differences, exact Unicode character evidence and best-span versus aggregate decision. Scores are manually supplied; no trained language encoder or dataset score claimed.', 'natural-language-inference': 'Single AI author checked scoped SNLI interpretation, HANS heuristic definitions and official binary label mapping. Six paired equations and four explained exercises verified by finite truth counts and witnesses: inclusion versus converse, missing existential import, role reversal, negation and inconsistent premises. Explicit logical forms over a fixed bounded domain are not automatic natural language parsing or arbitrary-domain proofs.'}
CHECKS={'text-summarization': [{'en': 'Single AI author checked extraction/generation, source faithfulness versus world factuality against scoped TextRank, ROUGE and Maynez definitions. Six paired equations and four explained exercises verified: Jaccard variant, normalized restart, contraction residual bound, independent star solution, greedy budget/redundancy and per-word clipped unigram overlap. Negation deletion F1 of12/13 is an original counterexample, not a benchmark result.', 'zh': '单AI作者依据限定TextRank、ROUGE与Maynez定义，核抽取/生成、源忠实与世界事实区分。六组公式与四解释练习已检：Jaccard变体、规范重启、收缩残差界、独立星图解、贪心预算/冗余及逐词截断重合。否定删除F1为12/13是原创反例，不是语料成绩。'}], 'question-answering': [{'en': 'Single AI author checked knowledge boundaries, non-learning lookup baseline, retrieval/reading split and scoped DrQA/unanswerable-task evidence. Six paired equations and four explained exercises verified, including mixture assumptions, TF-IDF hand case, conditional support-recall ceiling, denominator/coverage distinctions, exact source intervals and conflict abstention. The strict location grammar is original and does not reproduce DrQA or calibrated confidence.', 'zh': '单AI作者核知识边界、非学习查表基线、检索/阅读分工与限定DrQA/无答案任务证据。六公式四解释练习包含混合假设、TF-IDF手算、有条件的支持召回上界、分母/覆盖区别、精确字符证据与冲突拒答。位置语法原创，不冒充DrQA复现或校准信心。'}], 'reading-comprehension': [{'en': 'Single AI author checked scoped SQuAD task/evaluation and plausible unsupported candidates, separately from the original legal-span/NULL output layer. Six paired equations and four explained exercises verified: partition16, independent illegal mass11/18, alternative-label marginal loss, every endpoint/NULL gradient by central differences, exact Unicode character evidence and best-span versus aggregate decision. Scores are manually supplied; no trained language encoder or dataset score claimed.', 'zh': '单AI作者核限定SQuAD任务/评测与合理无依据候选，区分原创合法区间/NULL输出层。六公式四解释练习核Z=16、独立非法质量11/18、替代标签边缘损失、全部端点/NULL梯度中心差分、Unicode字符证据和最佳区间/汇总决策。分数手工提供，不声称训练语言编码器或数据集成绩。'}], 'natural-language-inference': [{'en': 'Single AI author checked scoped SNLI interpretation, HANS heuristic definitions and official binary label mapping. Six paired equations and four explained exercises verified by finite truth counts and witnesses: inclusion versus converse, missing existential import, role reversal, negation and inconsistent premises. Explicit logical forms over a fixed bounded domain are not automatic natural language parsing or arbitrary-domain proofs.', 'zh': '单AI作者核限定SNLI解释、HANS启发式定义及官方二分类映射。六公式四解释练习由有限真值计数/见证检验：包含与逆命题、无存在预设、角色反转、否定与不一致前提。固定有界域的显式逻辑式不是自动自然语言解析或任意域证明。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-011d-figures.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==74
    browser=json.loads((PENDING/'figures-011d/browser-final.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011d/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011d'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']==('engineering' if topic=='question-answering' else 'concept') and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-12',reviewMethod=METHODS[topic],reviewRecord=topic)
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
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-12','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVGs bind exact bilingual MDX. The four-topic group passed eight numeric/encoding checks and24 isolated language/width cases with four fallback fonts; eight actual screenshots inspected by the AI author. Literal-prose AST checked before freezing. Full article browser acceptance is separate; no human peer review.', 'zh': '四张计算SVG绑定真实双语程序；本组八项数值/编码检查、24组语言/宽度及四字体检查通过，AI作者实际查看八张截图。冻结前检查普通正文AST；完整文章页面验收另记，不称人工同行审校。'}],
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
    assert len(rows)==10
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-nlp-task-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_nlp_task_figures.py',ROOT/'tests/test_nlp_task_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011d.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==82
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered four topics and ten deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
