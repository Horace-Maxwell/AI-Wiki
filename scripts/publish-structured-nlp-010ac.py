"""One-time 010ac registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-010'
TOPICS=('part-of-speech', 'named-entity-recognition', 'constituency-parsing', 'dependency-parsing', 'contextual-embeddings')
METHODS={'part-of-speech': 'Codex single-AI-author technical check: scoped TnT model/estimation and pinned NLTK HMM; nine paired equations and four explained exercises. First-order additive teaching model with BOS/EOS differs from TnT second-order interpolation. Exact path enumeration, Viterbi, evidence and token posteriors, UNK training-only vocabulary, end-event reversal, finite boundaries and stated dense costs. Synthetic accuracy is not a corpus benchmark; no human peer review.', 'named-entity-recognition': 'Codex single-AI-author technical check: scoped neural NER/CoNLL papers and pinned tagger model/loader; eight paired equations and four explained exercises. Lexical linear CRF with hard BIO2 masks differs from LSTM/IOBES source model. Exact partition, node/edge marginals, expected-minus-gold gradients, repeated rows, offset stability, IOB1 conversion, exact entity metrics and O-token inflation. Actual 45-parameter difference fixture; no corpus or author-code reproduction.', 'constituency-parsing': 'Codex single-AI-author technical check: scoped Collins PCFG notes and Penn Treebank introduction/annotation; nine paired equations and four explained exercises. CNF binary/lexical CKY, log-space Viterbi/inside, positive tree counts and partial chart semantics. Independent derivation/Catalan oracle, 4/7 attachment posterior, local rule normalization versus finite-tree mass 1/3, boundaries and underflow. No real-treebank or full grammar conversion implementation.', 'dependency-parsing': 'Codex single-AI-author technical check: scoped Eisner and McDonald arc-factored/projectivity methods; six paired equations and four explained exercises. Fixed arc max-sum projective chart with left root and explicit single-root condition differs from source probabilistic training. Independent parent enumeration/subtree projectivity, forbidden arcs, root policy reversal, overflow, UAS/LAS and filtered denominators. MST described but not implemented; no benchmark reproduction.', 'contextual-embeddings': 'Codex single-AI-author technical check: scoped ELMo/BERT methods and pinned bilm-tf scalar mix; ten paired equations and four explained exercises. Two-layer bidirectional tanh teaching LM differs from ELMo LSTM/character CNN and BERT. Before-token prediction versus after-token representation, 55-parameter complete finite differences, 154-parameter toy training, frozen softmax layer mix/free gamma gradients, directional probability masses versus unnormalized product, conditional 80/10/10 masking and explicit dense costs. Toy loss/vector distances do not establish semantic quality.'}
CHECKS={'part-of-speech': [{'en': 'Codex single-AI-author technical check: scoped TnT model/estimation and pinned NLTK HMM; nine paired equations and four explained exercises. First-order additive teaching model with BOS/EOS differs from TnT second-order interpolation. Exact path enumeration, Viterbi, evidence and token posteriors, UNK training-only vocabulary, end-event reversal, finite boundaries and stated dense costs. Synthetic accuracy is not a corpus benchmark; no human peer review.', 'zh': '单AI作者核对双语九组公式和四解释习题：一阶加性HMM与TnT二阶插值区分；训练词表UNK、显式BOS/EOS、Viterbi与词元后验、手算207/6250和18/23、句尾事件反转、有限边界及稠密成本。六词元合成数据准确率不冒充真实语料结果。'}], 'named-entity-recognition': [{'en': 'Codex single-AI-author technical check: scoped neural NER/CoNLL papers and pinned tagger model/loader; eight paired equations and four explained exercises. Lexical linear CRF with hard BIO2 masks differs from LSTM/IOBES source model. Exact partition, node/edge marginals, expected-minus-gold gradients, repeated rows, offset stability, IOB1 conversion, exact entity metrics and O-token inflation. Actual 45-parameter difference fixture; no corpus or author-code reproduction.', 'zh': '单AI作者核对双语八组公式和四解释习题：词汇线性CRF、硬BIO2与原模型LSTM/IOBES区分；11合法与25无约束路径、节点/边后验、期望减金标梯度、重复行、偏移稳定性、45参数差分、IOB1转换、实体精确匹配及非实体词元准确率膨胀。未复现语料基准。'}], 'constituency-parsing': [{'en': 'Codex single-AI-author technical check: scoped Collins PCFG notes and Penn Treebank introduction/annotation; nine paired equations and four explained exercises. CNF binary/lexical CKY, log-space Viterbi/inside, positive tree counts and partial chart semantics. Independent derivation/Catalan oracle, 4/7 attachment posterior, local rule normalization versus finite-tree mass 1/3, boundaries and underflow. No real-treebank or full grammar conversion implementation.', 'zh': '单AI作者核对双语九组公式和四解释习题：二元/词汇CNF、对数CKY最优与Inside、正概率树计数、部分图表；独立推导和Catalan枚举、4/7附着后验、局部归一化但有限树概率1/3反例、下溢和边界。未实现完整树库转换或训练。'}], 'dependency-parsing': [{'en': 'Codex single-AI-author technical check: scoped Eisner and McDonald arc-factored/projectivity methods; six paired equations and four explained exercises. Fixed arc max-sum projective chart with left root and explicit single-root condition differs from source probabilistic training. Independent parent enumeration/subtree projectivity, forbidden arcs, root policy reversal, overflow, UAS/LAS and filtered denominators. MST described but not implemented; no benchmark reproduction.', 'zh': '单AI作者核对双语六组公式和四解释习题：固定弧分数、左侧根、单根子约束及完整/不完整图表；独立父数组枚举与包含节点本身的子树投射性、禁弧、根政策反转、溢出和UAS/LAS分母。仅解释MST，不冒充实现或真实基准。'}], 'contextual-embeddings': [{'en': 'Codex single-AI-author technical check: scoped ELMo/BERT methods and pinned bilm-tf scalar mix; ten paired equations and four explained exercises. Two-layer bidirectional tanh teaching LM differs from ELMo LSTM/character CNN and BERT. Before-token prediction versus after-token representation, 55-parameter complete finite differences, 154-parameter toy training, frozen softmax layer mix/free gamma gradients, directional probability masses versus unnormalized product, conditional 80/10/10 masking and explicit dense costs. Toy loss/vector distances do not establish semantic quality.', 'zh': '单AI作者核对双语十组公式和四解释习题：两层双向tanh与ELMo/BERT区别、预测前状态防目标泄漏、55参数完整差分、154参数训练、冻结层softmax混合与自由gamma梯度、双向概率乘积不归一、条件80/10/10掩码及稠密成本。损失下降和向量距离不证明语义能力。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-010ac.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==123
    browser=json.loads((PENDING/'figures-010ac/browser-final.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-010ac/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-010ac'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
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
            'checks':CHECKS[topic]+[{'en':'Four original SVGs bind the exact MDX program. Nine figure tests validate numeric results, encodings and dependency arc geometry. Thirty standalone language/width cases and four fallback fonts passed; ten desktop/mobile screenshots were actually inspected. The original false arc crossing and its correction evidence are preserved. Complete article browser acceptance is separate; no human peer review or upstream execution.', 'zh':'四张原创SVG绑定真实MDX程序。九项图检查核数值、编码及依存弧几何；30组独立语言/宽度组合与四备用字体验证通过，实际查看十张桌面/手机截图。保留原假交叉与纠错证据。完整文章浏览器验收另记，无人工同行审校或上游执行。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen=set()
    for meta in metadata.values():
        for s in meta['sources']:
            assert s['id'] not in seen and not re.search(r"['\"]"+re.escape(s['id'])+r"['\"]",original),s['id']
            seen.add(s['id']);values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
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
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-structured-nlp-examples.py'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_structured_nlp_figures.py',ROOT/'tests/test_structured_nlp_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-010ac.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==133
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered five topics and twelve sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
