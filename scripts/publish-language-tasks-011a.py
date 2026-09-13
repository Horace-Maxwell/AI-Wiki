"""One-time 011a registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-011'
TOPICS=('semantic-role-labeling', 'coreference', 'information-extraction', 'relation-extraction', 'sentiment-analysis', 'text-classification')
METHODS={'semantic-role-labeling': 'Single AI author checked eight paired equations and four explained exercises against scoped Gildea/Jurafsky and PropBank passages. Given predicates and spans; optional unique core roles, repeated modifiers, non-overlap and predicate exclusion. Independent subset enumeration validates partition, marginals, maximum set and all linear-score gradients. Hand Z=21, marginals12/21,3/21,15/21 and alternative threshold6.5 checked. Toy training is not automatic full SRL or a corpus result.', 'coreference': 'Single AI author checked nine paired equations and four explained exercises against scoped Lee2017, pinned author scoring/loss code and Pradhan2014. Supplied ordered mentions, zero dummy, available gold antecedent marginalization and full score gradients checked. Independent six-forest enumeration distinguishes MAP forest0.22 from partition mass0.33; permutation oracle checks bounded CEAF matching. MUC/B3/CEAF missing, spurious and singleton conventions stated. Pradhan worked fixture attributed; no text encoder, official file scorer or corpus reproduction.', 'information-extraction': 'Single AI author checked the engineering workflow, three paired equations and four explained exercises against scoped NLTK pipeline and Angeli clause/context passages. Controlled grammar with explicit entity registry preserves document/field offsets, dates, negation, modality, attribution, rejection reasons and conflicting source records. Seven synthetic documents yield qualified F1=10/11 versus stripped4/11; counts5/0/1 versus2/3/4 checked. Initial conditional misparse and corrected registry requirement retained. No entity linking, real-world truth verification or business performance claim.', 'relation-extraction': 'Single AI author checked six paired equations and four explained exercises against scoped Mintz2009 and SemEval2010. Supplied directed entity pairs, order-sensitive lexical count bags, train-only vocabulary and full softmax gradients checked by25-parameter differences. Two-family direction-aware macro F1 excludes OTHER from the mean while preserving errors: twenty correct OTHER change accuracy1/4 to21/24 but macro stays1/4. Entity-pair split leakage checked. New-name tests reuse templates; no knowledge-base alignment, official nine-relation scorer or semantic generalization claim.', 'sentiment-analysis': 'Single AI author checked four paired equations and four explained exercises against scoped Pang2002 and SemEval2014. Given aspects, local English lexicon, clause/window negation, modifier factors and separate positive/negative evidence are explicit. Conflict versus neutral at net zero, not-only failure, assigned sarcastic intent and six-case ablation are retained. Both accuracies4/6 with different errors; macro F1 .75 versus2/3; intensified negative score-3 checked. Unpublished prerequisite links point to the catalogue. No VADER, trained sarcasm detector or ABSA benchmark reproduction.', 'text-classification': 'Single AI author checked seven paired equations and four explained exercises against scoped IIR multinomial NB/evaluation and Pang2002. Training-only document-frequency vocabulary and priors, repeated token counts, stable smoothing, OOV/empty prior-only inference and group-separated validation selection checked. Hand posteriors9/14 and81/106, majority baseline, unknown words, ambiguous error and six-ticket abstention denominators are explicit:3/6 coverage and all-ticket accuracy versus3/3 accepted accuracy. Prediction cost includes input scanning and empty-document class scoring. Synthetic threshold .7 is illustrative and uncalibrated.'}
CHECKS={'semantic-role-labeling': [{'en': 'Single AI author checked eight paired equations and four explained exercises against scoped Gildea/Jurafsky and PropBank passages. Given predicates and spans; optional unique core roles, repeated modifiers, non-overlap and predicate exclusion. Independent subset enumeration validates partition, marginals, maximum set and all linear-score gradients. Hand Z=21, marginals12/21,3/21,15/21 and alternative threshold6.5 checked. Toy training is not automatic full SRL or a corpus result.', 'zh': '单AI作者核对八组公式和四解释练习：限定Gildea/Jurafsky及PropBank段落；给定谓词区间、核心角色可选但唯一、修饰角色可重复、不重叠且排除谓词。独立集合枚举核分区函数、边缘、最优集合及全部梯度；核Z=21、三边缘和6.5切换阈值。玩具训练不冒充完整SRL或语料成绩。'}], 'coreference': [{'en': 'Single AI author checked nine paired equations and four explained exercises against scoped Lee2017, pinned author scoring/loss code and Pradhan2014. Supplied ordered mentions, zero dummy, available gold antecedent marginalization and full score gradients checked. Independent six-forest enumeration distinguishes MAP forest0.22 from partition mass0.33; permutation oracle checks bounded CEAF matching. MUC/B3/CEAF missing, spurious and singleton conventions stated. Pradhan worked fixture attributed; no text encoder, official file scorer or corpus reproduction.', 'zh': '单AI作者核对九组公式及四解释练习：限定Lee2017、固定作者代码与Pradhan2014；有序给定提及、零dummy、可用金标先行词边缘化和全打分梯度。六森林枚举核0.22与分组0.33差别，排列核有界CEAF匹配。说明缺失、额外提及及单例约定，Pradhan例题注明来源；未复现文本编码器、官方文件评分器或语料。'}], 'information-extraction': [{'en': 'Single AI author checked the engineering workflow, three paired equations and four explained exercises against scoped NLTK pipeline and Angeli clause/context passages. Controlled grammar with explicit entity registry preserves document/field offsets, dates, negation, modality, attribution, rejection reasons and conflicting source records. Seven synthetic documents yield qualified F1=10/11 versus stripped4/11; counts5/0/1 versus2/3/4 checked. Initial conditional misparse and corrected registry requirement retained. No entity linking, real-world truth verification or business performance claim.', 'zh': '单AI作者核工程流程、三组公式和四解释练习，引用限定NLTK流程与Angeli语境段落。受限文法须给定实体表，保留原文偏移、日期、否定、可能性、引述、拒绝理由及冲突证据。七份虚构文档的F1为10/11对4/11，计数分别5/0/1与2/3/4。保留初次条件句误解析及实体表纠错；无实体链接、现实真伪或业务收益主张。'}], 'relation-extraction': [{'en': 'Single AI author checked six paired equations and four explained exercises against scoped Mintz2009 and SemEval2010. Supplied directed entity pairs, order-sensitive lexical count bags, train-only vocabulary and full softmax gradients checked by25-parameter differences. Two-family direction-aware macro F1 excludes OTHER from the mean while preserving errors: twenty correct OTHER change accuracy1/4 to21/24 but macro stays1/4. Entity-pair split leakage checked. New-name tests reuse templates; no knowledge-base alignment, official nine-relation scorer or semantic generalization claim.', 'zh': '单AI作者核六组公式及四解释练习，引用限定Mintz2009与SemEval2010。给定有向实体对、顺序词汇计数袋、训练词表及完整softmax梯度，25参数差分验证。两关系族均值排除OTHER但保留其错误，增加20个正确OTHER使准确率1/4变21/24而宏F1仍1/4；核实体对分组泄漏。新名称仍用旧句型，无知识库对齐、官方九关系评分器或语义泛化主张。'}], 'sentiment-analysis': [{'en': 'Single AI author checked four paired equations and four explained exercises against scoped Pang2002 and SemEval2014. Given aspects, local English lexicon, clause/window negation, modifier factors and separate positive/negative evidence are explicit. Conflict versus neutral at net zero, not-only failure, assigned sarcastic intent and six-case ablation are retained. Both accuracies4/6 with different errors; macro F1 .75 versus2/3; intensified negative score-3 checked. Unpublished prerequisite links point to the catalogue. No VADER, trained sarcasm detector or ABSA benchmark reproduction.', 'zh': '单AI作者核四组公式及四解释练习，引用限定Pang2002和SemEval2014。明确给定方面、英语词典、分句窗口否定、强度因子与正负证据分存；保留零净分的冲突/中性、not-only错误、设定讽刺意图和六例消融。准确率同为4/6，宏F1为.75与2/3，负向增强为-3。未出版先修跳目录；不是VADER、训练讽刺检测器或ABSA基准复现。'}], 'text-classification': [{'en': 'Single AI author checked seven paired equations and four explained exercises against scoped IIR multinomial NB/evaluation and Pang2002. Training-only document-frequency vocabulary and priors, repeated token counts, stable smoothing, OOV/empty prior-only inference and group-separated validation selection checked. Hand posteriors9/14 and81/106, majority baseline, unknown words, ambiguous error and six-ticket abstention denominators are explicit:3/6 coverage and all-ticket accuracy versus3/3 accepted accuracy. Prediction cost includes input scanning and empty-document class scoring. Synthetic threshold .7 is illustrative and uncalibrated.', 'zh': '单AI作者核七组公式及四解释练习，引用限定IIR多项式朴素贝叶斯/评测和Pang2002。核训练文档频率词表与先验、重复词计数、稳定平滑、未见/空文本先验推断及分组验证选择。手算后验9/14、81/106，多数基线、歧义错误和六工单拒答分母明确：覆盖及全体准确率3/6，已答准确率3/3。复杂度包含输入扫描及空文档类别打分；阈值.7未经校准。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-011a.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==129
    browser=json.loads((PENDING/'figures-011a/browser.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-011a/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-011a'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']==('engineering' if topic=='information-extraction' else 'concept') and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
        containers['topic-guides.json'][topic]={'level':'intermediate','objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/nlp'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-12','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four original computed SVGs bind exact bilingual MDX. Eleven figure checks and36 isolated language/width cases with four fallback fonts passed; six actual desktop/mobile screenshots inspected by this AI author. This is separate from final full-page browser acceptance, with no human peer-review claim.', 'zh': '四张原创计算SVG绑定双语MDX；十一项图检查、36组独立语言/宽度组合和四备用字体通过；本AI作者实际查看六张桌面/手机截图。完整页面验收另记，不称人工同行审校。'}],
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
    assert len(rows)==13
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-language-task-examples.py','render-structured-nlp-examples.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_language_task_figures.py',ROOT/'tests/test_language_task_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-011a.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==141
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered six topics and thirteen deduplicated sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
