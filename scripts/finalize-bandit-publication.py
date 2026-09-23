"""Record final 014i acceptance only after viewing the specified page captures."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014i'
BASE='69b367396a85691b36517dd19e44adb9c23f9456'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,data):
    with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    target=P/'publication-validation-014i.json';assert not target.exists()
    checks=[('types','npm run check','Result (177 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 697'),('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6002 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1394 pages'),('links','.venv/bin/python scripts/check-links.py','6038 display equations verified across 1464 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/bandit.spec.ts','5 passed')]
    commands=[]
    for name,command,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==697 and coverage['actual']['articles']==1394
    stage=json.loads((P/'stage-validation-014i.json').read_text());assert stage['status']=='passed' and stage['formalTests']==92
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1536
    settings=json.loads((P/'settings-014i.json').read_text());screenshots=[]
    for topic in settings:
        for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
            name=f'aiwiki-014i-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name
            assert src.exists() and not dest.exists();shutil.copy2(src,dest);screenshots.append(str(dest.relative_to(R)))
    spec=importlib.util.spec_from_file_location('bandit_preparer',R/'scripts/prepare-bandit-publication.py')
    prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
    # Prior substantive bilingual review is explicit, topic-specific and retained verbatim.
    audit=(P/'source-evidence-014i-drafts.md').read_text()
    rows={line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:4]] for line in audit.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in settings}
    assert set(rows)==set(settings)
    quality={}
    for topic,row in settings.items():
        evidence={
            'independence': '五个不同问题：探索成本与速度、部分反馈及遗憾、置信指数、后验采样、情境决策与日志评估；共享实验不重复推导。',
            'technical_precision': prep.DETAILS[topic][1],
            'understandability': rows[topic][0],
            'engagement': rows[topic][1],
            'reproducibility': '原型50、实际MDX70、图12、联合82与正式92检查有重叠；五独立程序执行，无原型回退，另有精确分数手算。检查概率、负收益差、SE、指数、后验密度和日志评估。',
            'exercises': rows[topic][1],
            'bilingual': f"逐节观点、假设、数字、程序、四问答、引用完整对应；{row['formulas']}数学块字节一致。图的所有说明两语齐全。",
            'sources': 'source-evidence-014i.md和settings.sourceLocators记录本次实际核读位置；旧书Source精确复用，新增review采用2026-09-23实际页范围。四新Source已登记；工作稿不冒充2018终稿，Russo明确2020v3；Silver公式错误回到Auer原文纠正，不把未核实验摘要当复现。',
            'visual': '本题中文手机、英文桌面、中文手机图三张最终页面截图实看；另两张选定独立图与六响应式组合；最终十张中七张直接重看，三张与已看图片逐字节相同。不声称整篇逐像素或其他浏览器验收。',
        }
        quality[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ['en','zh']})
    write(P/'quality-review-014i.json',dict(date='2026-09-23',scope='Five substantive AI self-checks with final rendered pages; no independent human or whole-edition acceptance.',topics=quality))
    doc=R/'docs/research/014-bandit-publication.md'
    with doc.open('x') as f:f.write("""# 014i：探索与老虎机五题出版验收

2026-09-23，事实截点2026-09-04。新增探索与利用、多臂老虎机、UCB、汤普森采样、上下文老虎机五题十篇；32公式对、20解释问答对、五原创程序、20SVG、四新Source和一精确复用Source。累计697题/1394正文、1536Sources、620Python+1Prolog，第14批47/50。

## 内容与证据

五题分别围绕信息价值、部分反馈记账、置信指数、后验参数抽样及情境/日志分布展开。双按钮噪声锁定与三Bernoulli实验分开；同一六次轨迹的1.15−0.95=0.20区分动作均值损失和观测噪声。UCB先初始化、使用已完成全局时钟，计数界乘gap产生倒数gap遗憾项。TS的Beta(2,1)胜Uniform概率2/3来自积分；不把参数样本当新奖励。两情境模型的固定动作基线0.60、情境oracle0.85和非均匀匹配0.81用途分开。

[研究](../../editorial/pending-014/source-evidence-014i.md)、[逐篇双语自查](../../editorial/pending-014/source-evidence-014i-drafts.md)记录实际范围：旧教材工作稿指定页；Auer2002定义/定理1与核心证明；Russo明确2020v3的Beta-Bernoulli章节；Silver2015讲义指定页；Li2010的disjoint LinUCB与均匀日志replay证明。三张源页实看。Silver PDF20底部遗憾式错误，以Auer定理为准；Russo2017初稿、2018期刊、2020版本分开。旧Source对象保全，新review写入本次页码。不复现论文原基准或引摘要点击提升当已核结论。

作者GitHub项目固定f28d3bbe，只读README和MIT许可，借鉴实验职责、种子与运行规模区分；不复制/运行上游代码。程序与图均原创，Source和图片范围不混淆。全部为单AI作者自查，非独立人工专家审校。

## 验证与修订

50原型、70实际MDX、12计算图、82联合、92正式候选检查存在重叠；另有Fraction、多项式积分与手算逆矩阵核数字。八项隔离检查通过后冻结30payload，51候选文件与生产相同。全量6002算法、60Vitest、177类型文件与2KaTeX守卫通过。最终构建1394搜索正文、1464HTML，内部链接与6038显示公式通过。

五条双语E2E检查文章身份、公式、来源、别名/正文搜索、同题切换、先修跳转、键盘锚点、测验、复制回调及390/768/1536布局。15张最终文章截图实看。独立图30组合通过；十张当前选定截图中七张直接重看、三张与之前已看图逐字节一致（实际比对，未推断PNG身份）。Browser plugin not available，使用已安装Chrome与仓库Playwright；复用4323，最终静态测试4325。复制回调使用替身，未重测共享进度/收藏或其他浏览器，局部验收不等于整版。

早期原型拒绝0.0动作校验与0.55→0.60基线纠错保留；正文UCB的臂内i.i.d./跨臂独立条件也保留初稿。图测试先后暴露三个机器舍入量级的精确相等断言，保留失败后改为明确1e−12绝对容差，程序和图数据未裁零或改值。浏览器发现两个英文手机标题在monospace回退越界，缩短后重验；实看后移动不同实验的指标、补600次拉取/探索速度并本地化卡片。初版、reviewed、最终图及相关输入SHA全部保留。正文冻结后未修改。

[质量记录](../../editorial/pending-014/quality-review-014i.json)、[保全](../../editorial/pending-014/preservation-014i-publication.json)、[最终证据](../../editorial/pending-014/publication-validation-014i.json)绑定真实文件。私有备份与准确SHA CI另核，空CI不视作成功。

## 继续建设

尚缺303题/606正文、200实质论文导读、配套深化与整版验收。下一组[014j](../../editorial/pending-014/intake-014j.md)为DQN、经验回放、目标网络，目前只规划。默认单代理；任一已知账户窗口剩余≤20%时保存并暂停，最近周余66%，五小时未返回。完整目标继续有效。
""")
    p=R/'README.md';text=p.read_text();assert text.count('692 个主题的 1,384 篇')==1;p.write_text(text.replace('692 个主题的 1,384 篇','697 个主题的 1,394 篇'))
    summary='第14批探索与老虎机五题新增十篇、32公式对、20问答对、4新来源、20SVG，本批47/50。92正式候选后冻结30payload；6002算法、60Vitest、177类型文件、1394索引、1464HTML/6038公式及五双语E2E通过，15最终页面截图实看。见[出版验收](research/014-bandit-publication.md)。累计697题/1394正文，仍缺303题/606正文、200实质导读与配套深化；接续DQN/回放/目标网络三题。'
    p=R/'docs/PROGRESS.md';text=p.read_text();split=text.index('第14批MC、TD与资格迹六题');first=text[:split]
    for a,b in [('692','697'),('1,384','1,394'),('615','620'),('第14批42/50','第14批47/50')]:first=first.replace(a,b)
    p.write_text(first+summary+'\n\n'+text[split:])
    p=R/'docs/QA.md';p.write_text('# 2026-09-23：014i探索与老虎机五题\n\n'+summary+'\n\n单AI自查；输入边界/模型基线、独立性假设、浮点断言、手机标题和图中实验范围修订均保留实际记录。\n\n---\n\n'+p.read_text())
    p=P/'NEXT.md';p.write_text("""# 014i五题出版验收完成；接续014j最后三题

累计697题/1394正文、1536Sources、620Python+1Prolog，第14批47/50。新增十篇、32公式对、20问答对、四新Source、一精确复用、20SVG。92正式候选后冻结30payload，51候选文件等于生产。6002算法、60Vitest、177类型文件、五双语E2E和15最终文章截图实看通过。见[验收](../../docs/research/014-bandit-publication.md)。

禁止重跑014i configure/build/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014i-integrated.json与stage-validation-014i.json，最终publication-validation-014i.json。旧书Source对象保持原样，新review带sourceLocators新范围；2020v3不能当2018版本字节，Silver错式以Auer原文为准。单AI自查，没有上游代码或原基准复现，冻结后正文未修改。

图当前输入figure-inputs-014i-final.json、数值figure-tests-014i-final.txt、浏览器figure-evidence-014i（来自final缓存）。initial/reviewed记录保留历史失败/旧版本；七张最终选定图直接重看，三张中文图实际字节相同于已看reviewed图。不要按SVG没变就猜PNG相同。箭头删除、AST读取模型、浮点断言、手机标题、实验说明与中文卡片的修订均在figure-revisions-014i。旧原型contextual.stdout.txt仍是0.55旧初版，当前stdout.json及冻结输出已为0.60。

基线69b367396a85691b36517dd19e44adb9c23f9456；旧生产/来源/冻结/恢复payload保全，十个既有MDX草稿只可逆插图。复用4323，最终静态4325；私有远端准确SHA与CI另核，空CI不是通过。

下一组[intake-014j.md](intake-014j.md)：dqn、experience-replay、target-networks，仅规划，未新研究/程序/正文。总目标尚缺303题/606正文、200实质导读和配套深化/整版验收。默认单代理，完整目标继续。任一已知额度窗口剩余≤20%时保存并暂停，最近周余66%，五小时未返回。

---

"""+p.read_text())
    subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-014','--group','014i','--output','editorial/pending-014/preservation-014i-publication.json'],cwd=R,check=True)
    files={Path(__file__),doc,P/'quality-review-014i.json',P/'preservation-014i-publication.json',P/'stage-validation-014i.json',P/'checkpoint-014i-integrated.json',P/'source-evidence-014i.md',P/'source-evidence-014i-drafts.md',P/'viewed-source-pages-014i.json',R/'docs/coverage.json',R/'tests/e2e/bandit.spec.ts'}
    files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    write(target,dict(status='passed',date='2026-09-23',topics=5,articles=10,pairedEquations=32,exercisePairs=20,newSources=4,exactSourceReuses=['rl-draft-2015'],svgFiles=20,formalCandidateTests=92,algorithmRegressionTests=6002,vitestTests=60,typeCheckedFiles=177,indexedArticles=1394,htmlPages=1464,displayEquations=6038,bilingualE2EFlows=5,viewedPageScreenshots=screenshots,commands=commands,scope='Exact frozen candidates and final publication; 15 selected page captures actually viewed. Single AI author; no independent human or whole-edition acceptance. Private backup/CI checked separately.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)}))
    print('014i final publication recorded; complete 1000-topic goal remains active.')


if __name__=='__main__':main()
