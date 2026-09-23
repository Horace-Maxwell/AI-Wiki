"""Record 014f after real complete-page review; preserve the preceding edition."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014f'
BASE='a1bc2abf95aeee229d699ca408064ccfe0ddb41b'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,value):
    with path.open('x') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    target=P/'publication-validation-014f.json';assert not target.exists()
    checks=[('types','npm run check','Result (174 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 680'),('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 5715 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1360 pages'),('links','.venv/bin/python scripts/check-links.py','5824 display equations verified across 1430 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/retrieval-evaluation.spec.ts','2 passed')]
    commands=[]
    for name,command,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==680 and coverage['actual']['articles']==1360
    stage=json.loads((P/'stage-validation-014f.json').read_text());assert stage['status']=='passed' and stage['formalTests']==40
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    source_count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert source_count==1525
    settings=json.loads((P/'settings-014f.json').read_text());screenshots=[]
    for topic in settings:
        for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
            name=f'aiwiki-014f-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name
            assert src.exists() and not dest.exists();shutil.copy2(src,dest);screenshots.append(str(dest.relative_to(R)))
    # Only execute after the author has actually viewed these six final captures.
    quality={}
    for topic,row in settings.items():
        evidence={
            'independence': '检索指标固定判断表计算；相关性标注研究表怎样产生及缺失，问题不同。',
            'technical_precision': '核AP全部正例分母、RR首命中、原始/教材DCG区别、宏微权重及None策略。' if topic=='retrieval-metrics' else '核缺失不等于0、选择与判断分开、交集一致率、仲裁理由和压缩位置；未声称机会校正或人工研究。',
            'understandability': '从a/u/b/c与两已知正例解释分母，逐项推到AP/RR/nDCG及查询汇总。' if topic=='retrieval-metrics' else '日历导入的具体需求、0/1/2准则、A/B/C候选池到0/1/0.5反例。',
            'engagement': 'b/a同排序不同增益得分0.709810/0.796708；RR1可以掩盖漏掉正例。' if topic=='retrieval-metrics' else '不改变排序，仅换缺失处理得到0/1/0.5；加深旧池仍找不到e/f。',
            'reproducibility': '两原型19项、实际MDX27项、图9项、联合36项、正式40项通过，各阶段重叠；标准库程序真实执行。',
            'exercises': '四类解释答案逐题自查；AP7/12、配对交集二元1/2等手算与边界条件对应。',
            'bilingual': f"逐节论点/定义/假设/数字/四问答/引用完整对应；{row['formulas']}数学块和程序字节相同，复制数学不代替翻译核对。",
            'sources': 'source-evidence-014f.md记录实际页/节。五Source候选已登记；RN不是ACM期刊版，TREC会议年不冒充出版年，RR源码许可差异只读不复制。',
            'visual': '每题中文手机首页、英文桌面首页、中文手机图三张最终截图实看；另四选定独立图与12响应式组合。没有声称整篇逐像素审查。',
        }
        quality[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ['en','zh']})
    write(P/'quality-review-014f.json',dict(date='2026-09-23',scope='Two substantive AI self-checks and final page review; not independent human review or whole-edition acceptance.',topics=quality))
    doc=R/'docs/research/014-retrieval-evaluation-publication.md';assert not doc.exists()
    with doc.open('x') as f:f.write('''# 014f：检索指标与相关性标注出版验收

2026-09-23，事实截点2026-09-04。新增两题四篇、11公式对、8解释问答对、两原创标准库程序、8SVG、五新来源。累计680题/1360正文、1525Sources、603Python+1Prolog，第14批30/50。

## 正文、来源与修订

指标篇固定判断表，解释P/Recall、AP/MAP、RR/MRR、DCG/nDCG与边界；标注篇研究需求、准则、池化、分歧和未知项。原始DCG简报与教材公式分别注明，查询集合、同分和零分母策略明确。池化例的0/1/0.5均实际计算，不假冒TREC或人类实验。两语逐节检查，四类练习有解释答案，单AI作者自查，不是独立人工审校。

实际核读见[研究](../../editorial/pending-014/source-evidence-014f.md)。三份PDF与历史NIST短页按记录范围读取；两页公式实看。GitHub固定版本只读选定README/许可及RR短实现。trec_eval根许可与文件头文字不同，只链接；无上游代码复制/执行。动态latest页面和Voorhees摘要仅发现线索，未冒充原论文或截点前新版本事实。

初始目录ID错误在写入前修正；首次27项MDX检查发现precision-recall只有目录，保全旧稿后改接现有model-evaluation。图手机标题回退字体越界修短，中文句号孤行先缩句仍失败，实际复看后分为两短段；各版本SVG/renderer/截图保全。正文冻结后未更改。

## 检查与保全

19原型、27实际MDX、9图、36联合、40正式候选检查有重叠，不能相加。隔离目录七项检查全部通过后冻结12payload；24候选文件与生产一致。全量5715算法、60Vitest、174类型文件及2KaTeX守卫通过。最终构建1430HTML、1360搜索正文，内部链接与5824显示公式通过。

两条双语E2E检查标题/公式、别名和正文词搜索、同题切换、先修跳转、测验、代码复制回调、390/768/1536布局和局部滚动。六张最终页面截图实际查看；四张当前选定独立图实看、12响应式组合。Browser plugin not available，使用已有Chrome与仓库Playwright；原4323预览复用，静态4325独立测试。复制回调使用替身；其他浏览器、未改动的收藏/进度未重跑，不声称完整专家审校或整版完成。

旧生产/来源/冻结/恢复payload保全见[保全](../../editorial/pending-014/preservation-014f-publication.json)，[质量](../../editorial/pending-014/quality-review-014f.json)与[最终验收](../../editorial/pending-014/publication-validation-014f.json)绑定文件SHA。私有远端及准确SHA的CI另核；没有CI记录不等于成功。

## 继续

仍缺320题/640正文、200实质论文导读与配套深化/整版验收。下一组为[强化学习基础六题](../../editorial/pending-014/intake-014g.md)，目前仅规划。任一已知账户窗口剩余≤20%时保存并暂停goal；当前周余81%，五小时未返回。默认单代理。
''')
    p=R/'README.md';s=p.read_text();assert s.count('678 个主题的 1,356 篇')==1;p.write_text(s.replace('678 个主题的 1,356 篇','680 个主题的 1,360 篇'))
    summary='第14批检索指标与相关性标注新增两题四篇、11公式对、8问答对、5新来源、8SVG，本批30/50。40正式候选通过后冻结12payload；5715算法、60Vitest、174类型文件、1360索引、1430HTML/5824公式、两双语E2E通过，六张最终页面图实看。见[出版验收](research/014-retrieval-evaluation-publication.md)。累计680题/1360正文，仍缺320题/640正文、200实质导读及配套深化；接续强化学习基础六题。'
    p=R/'docs/PROGRESS.md';s=p.read_text();split=s.index('第14批知识图谱、RDF/SPARQL');first=s[:split]
    for a,b in [('678','680'),('1,356','1,360'),('601','603'),('第14批28/50','第14批30/50')]:first=first.replace(a,b)
    p.write_text(first+summary+'\n\n'+s[split:])
    p=R/'docs/QA.md';p.write_text('# 2026-09-23：014f检索指标与相关性标注\n\n'+summary+'\n\n单AI自查；目录ID、未出版链接与图标题/孤行修订保留原件及失败证据。\n\n---\n\n'+p.read_text())
    handoff='''# 014f两题验收完成；接续强化学习基础六题

累计680题/1360正文、1525Sources、603Python+1Prolog，第14批30/50。两题四篇、11公式对、8问答对、5新来源、8SVG。40正式候选通过后冻结12payload，24候选文件等于生产；5715算法、60Vitest、174类型文件、两双语E2E通过，六张最终页面图实看。见[出版验收](../../docs/research/014-retrieval-evaluation-publication.md)。

禁止重跑014f configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。目录ID与未出版链接、图标题回退溢出/中文句号孤行的修订均保留；当前图为accepted，前面initial/reviewed/final是历史输入。当前候选证据checkpoint-014f-integrated.json和stage-validation-014f.json；冻结后正文未改。RN是研究简报，TREC2024题名年不当出版年；GitHub许可差异只读，无复制/执行。所有检查为单AI自查，非独立人工。

基线a1bc2abf95aeee229d699ca408064ccfe0ddb41b，所有旧生产/来源/冻结/恢复payload保全；这组草稿为本轮新建，不与旧baseline稿比。复用4323、静态4325。私有远端/准确SHA CI另查。下一组[intake-014g.md](intake-014g.md)：reinforcement-learning、rewards-returns、policies-values、policy-evaluation、policy-iteration、value-iteration，只规划，未新核资料/写作。完整目标仍缺320题/640正文、200实质导读和配套深化/整版验收。

用户停止线持续有效：任一已知账户窗口余量≤20%保存并暂停goal；最近周余81%，五小时未返回。默认单代理；保持原目标，不在小里程碑标记完成。

---

'''
    p=P/'NEXT.md';p.write_text(handoff+p.read_text())
    command=[str(R/'.venv/bin/python'),'scripts/verify-retrieval-evaluation-publication.py','--baseline',BASE,'--pending','editorial/pending-014','--group','014f','--output','editorial/pending-014/preservation-014f-publication.json']
    subprocess.run(command,cwd=R,check=True)
    files={Path(__file__),doc,P/'quality-review-014f.json',P/'preservation-014f-publication.json',P/'stage-validation-014f.json',P/'checkpoint-014f-integrated.json',P/'source-evidence-014f.md',P/'viewed-source-pages-014f.json',R/'docs/coverage.json',R/'tests/e2e/retrieval-evaluation.spec.ts'}
    files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    write(target,dict(status='passed',date='2026-09-23',topics=2,articles=4,pairedEquations=11,exercisePairs=8,newSources=5,svgFiles=8,formalCandidateTests=40,algorithmRegressionTests=5715,vitestTests=60,typeCheckedFiles=174,indexedArticles=1360,htmlPages=1430,displayEquations=5824,bilingualE2EFlows=2,viewedPageScreenshots=screenshots,commands=commands,scope='Exact frozen candidates and final publication, six page captures actually viewed. Single AI author, no independent human review, benchmark reproduction or whole-edition completion. Private backup/CI checked separately.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)}))
    print('014f final acceptance recorded; full 1000-topic goal remains active.')


if __name__=='__main__':main()
