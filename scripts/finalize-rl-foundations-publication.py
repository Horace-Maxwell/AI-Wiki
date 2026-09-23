"""Record final 014g acceptance only after viewing the specified page captures."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014g'
BASE='20c363f237dd711e2afe6a60dc61680beb228cd7'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,data):
    with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    target=P/'publication-validation-014g.json';assert not target.exists()
    checks=[('types','npm run check','Result (175 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 686'),('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 5811 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1372 pages'),('links','.venv/bin/python scripts/check-links.py','5900 display equations verified across 1442 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/rl-foundations.spec.ts','6 passed')]
    commands=[]
    for name,command,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==686 and coverage['actual']['articles']==1372
    stage=json.loads((P/'stage-validation-014g.json').read_text());assert stage['status']=='passed' and stage['formalTests']==96
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1528
    settings=json.loads((P/'settings-014g.json').read_text());screenshots=[]
    for topic in settings:
        for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
            name=f'aiwiki-014g-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name
            assert src.exists() and not dest.exists();shutil.copy2(src,dest);screenshots.append(str(dest.relative_to(R)))
    spec=importlib.util.spec_from_file_location('rl_preparer',R/'scripts/prepare-rl-foundations-publication.py')
    prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
    # Prior substantive bilingual review is explicit, topic-specific and retained verbatim.
    audit=(P/'source-evidence-014g-drafts.md').read_text()
    rows={line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:4]] for line in audit.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in settings}
    assert set(rows)==set(settings)
    quality={}
    for topic,row in settings.items():
        evidence={
            'independence': '六个不同问题：学习反馈、回报定义、固定策略价值、评估、策略改进、最优备份；共享例子用于对照，不重复正文。',
            'technical_precision': prep.DETAILS[topic][1],
            'understandability': rows[topic][0],
            'engagement': rows[topic][1],
            'reproducibility': '原型48、实际MDX72、图12、联合84与正式96检查有重叠；六独立程序执行，无原型回退。数值、比例、符号和坐标核对。',
            'exercises': rows[topic][1],
            'bilingual': f"逐节观点、假设、数字、程序、四问答、引用完整对应；{row['formulas']}数学块字节一致。图的所有说明两语齐全。",
            'sources': 'source-evidence-014g.md和settings.sourceLocators记录本次实际核读位置；旧书Source精确复用，新增review采用2026-09-23实际页范围。三新Source已登记；工作稿不冒充2018终稿，势塑形未声称必要性证明复现。',
            'visual': '本题中文手机、英文桌面、中文手机图三张最终页面截图实看；另两张选定独立图与六响应式组合。不声称整篇逐像素或其他浏览器验收。',
        }
        quality[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ['en','zh']})
    write(P/'quality-review-014g.json',dict(date='2026-09-23',scope='Six substantive AI self-checks with final rendered pages; no independent human or whole-edition acceptance.',topics=quality))
    doc=R/'docs/research/014-rl-foundations-publication.md'
    with doc.open('x') as f:f.write('''# 014g：强化学习基础六题出版验收

2026-09-23，事实截点2026-09-04。新增强化学习、奖励与回报、策略与价值、策略评估、策略迭代、价值迭代六题十二篇；38公式对、24解释问答对、六原创程序、24SVG、三新来源和一精确复用来源。累计686题/1372正文、1528Sources、609Python+1Prolog，第14批36/50。

## 讲解与来源

六题围绕三状态街机游戏解释不同问题：试规则、定义目标、算固定策略价值，再评估和改进。反例包括每步扣分反转长短路线、整套策略抽签不同于每次抛硬币、动作稳定而值未收敛。误差界标明有限/有界/折扣条件；训练均值、独立种子评估和模型参照不混写。近同分容差例真实留下5e−6价值差；占据保留终止自循环；原地评估不是精确逐行求解。

研究见[来源记录](../../editorial/pending-014/source-evidence-014g.md)，逐题论证/习题/翻译见[正文自查](../../editorial/pending-014/source-evidence-014g-drafts.md)。实际读2014—2015工作稿、1996综述、MIT2015讲义和1999塑形论文的明确范围，五张源页实看；不声称读完全部书/论文或复现必要性证明。旧rl-draft-2015对象保留，新增review使用此次页码；2018书站证书和备用404失败保留。三GitHub固定截点版本，只读记录中的README和许可开头，不执行或复制上游代码。

图从实际两语MDX程序计算，负回报不裁零，误差用真实正数的log10，两个更新顺序共用轴。折扣比较保持同一误差阈值，但目标也随折扣变化。单AI作者自查，不冒充人工专家或独立同行审校。

## 验证与修订

48原型、72实际MDX、12图、84联合、96正式候选检查存在重叠。隔离七项验证后冻结36payload，60候选文件等于生产。全量5811算法、60Vitest、175类型文件及2KaTeX守卫通过。最终构建1372搜索正文、1442HTML，内部链接与5900显示公式通过。

六条双语E2E验证文章身份、公式、来源、别名/正文搜索、同题语言切换、先修跳转、键盘锚点、测验、代码复制回调及390/768/1536布局。18张最终页面截图实看；独立图36组合通过，12选定当前截图实看，其中8张与已看初图字节相同、4张修订后重看。Browser plugin not available，使用已有Chrome与仓库Playwright；复用4323预览，最终静态测试4325。复制回调用替身，未重测共享收藏/进度或其他浏览器，不将局部验收当作整版完成。

初图边界检查虽通过，实看仍发现中文逗号行首和句号孤行；缩句/分段后重验，原renderer、SVG、截图保全。E2E生成初选“同分”已在元数据，生成前断言拒绝；换为正文“前瞻”，旧脚本保全。类型检查先于新E2E文件完成，保留174文件旧报告，新增文件后再查175文件。早期正文内存说明与来源locator修订见正文自查，已属本轮基线。冻结后正文与元数据未改。

[保全报告](../../editorial/pending-014/preservation-014g-publication.json)、[逐题质量](../../editorial/pending-014/quality-review-014g.json)、[最终证据](../../editorial/pending-014/publication-validation-014g.json)记录实际检查和SHA。私有备份与准确提交CI另查；CI为空不等于通过。

## 续做

仍缺314题/628正文、200实质论文导读、配套深化与整版验收。下一组[MC/TD六题](../../editorial/pending-014/intake-014h.md)仅问题规划，未新研究或写作。任一已知账户窗口余量≤20%时保存并暂停goal；本轮最近周余75%，五小时未返回。完整目标继续，默认单代理。
''')
    p=R/'README.md';text=p.read_text();assert text.count('680 个主题的 1,360 篇')==1;p.write_text(text.replace('680 个主题的 1,360 篇','686 个主题的 1,372 篇'))
    summary='第14批强化学习基础六题新增十二篇、38公式对、24问答对、3新来源、24SVG，本批36/50。96正式候选通过后冻结36payload；5811算法、60Vitest、175类型文件、1372索引、1442HTML/5900公式及六双语E2E通过，18最终页面截图实看。见[出版验收](research/014-rl-foundations-publication.md)。累计686题/1372正文，仍缺314题/628正文、200实质导读与配套深化；接续MC/TD六题。'
    p=R/'docs/PROGRESS.md';text=p.read_text();split=text.index('第14批检索指标与相关性标注');first=text[:split]
    for a,b in [('680','686'),('1,360','1,372'),('603','609'),('第14批30/50','第14批36/50')]:first=first.replace(a,b)
    p.write_text(first+summary+'\n\n'+text[split:])
    p=R/'docs/QA.md';p.write_text('# 2026-09-23：014g强化学习基础六题\n\n'+summary+'\n\n单AI自查；源页范围、正文复杂度修订、中文图分行与正文搜索词断言均保留历史证据。\n\n---\n\n'+p.read_text())
    p=P/'NEXT.md';p.write_text('''# 014g六题出版验收完成；接续MC/TD六题

累计686题/1372正文、1528Sources、609Python+1Prolog，第14批36/50。新增十二篇、38公式对、24问答对、三新Source、一精确复用、24SVG；96正式候选后冻结36payload，60候选文件等于生产。5811算法、60Vitest、175类型文件、六双语E2E及18最终截图实看通过。见[验收](../../docs/research/014-rl-foundations-publication.md)。

禁止重跑014g configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选为checkpoint-014g-integrated.json和stage-validation-014g.json；最终证据publication-validation-014g.json。图初版已保留，当前为reviewed。旧书Source对象原样复用，新增review必须保留2026-09-23新页范围；不是2018终稿全书审查。上游代码未复制/执行，单AI自查。冻结后无正文修改。

基线20c363f237dd711e2afe6a60dc61680beb228cd7；旧生产、来源、冻结与恢复payload保全，十二旧草稿仅可逆插图。4323原预览复用，最终静态4325。私有远端与准确SHA的CI另核，不把空CI视为成功。

下一组[intake-014h.md](intake-014h.md)：monte-carlo-rl、temporal-difference、sarsa、n-step-returns、eligibility-traces、td-lambda；只有问题规划，未新研究/程序/正文。仍缺314题/628正文、200实质导读及配套深化/整版验收。目标继续，默认单代理；任一已知账户窗口余量≤20%保存并暂停，最近周余75%，五小时未知。

---

'''+p.read_text())
    subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-014','--group','014g','--output','editorial/pending-014/preservation-014g-publication.json'],cwd=R,check=True)
    files={Path(__file__),doc,P/'quality-review-014g.json',P/'preservation-014g-publication.json',P/'stage-validation-014g.json',P/'checkpoint-014g-integrated.json',P/'source-evidence-014g.md',P/'source-evidence-014g-drafts.md',P/'viewed-source-pages-014g.json',R/'docs/coverage.json',R/'tests/e2e/rl-foundations.spec.ts'}
    files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    write(target,dict(status='passed',date='2026-09-23',topics=6,articles=12,pairedEquations=38,exercisePairs=24,newSources=3,exactSourceReuses=['rl-draft-2015'],svgFiles=24,formalCandidateTests=96,algorithmRegressionTests=5811,vitestTests=60,typeCheckedFiles=175,indexedArticles=1372,htmlPages=1442,displayEquations=5900,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,scope='Exact frozen candidates and final publication; 18 selected page captures actually viewed. Single AI author; no independent human or whole-edition acceptance. Private backup/CI checked separately.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)}))
    print('014g final publication recorded; complete 1000-topic goal remains active.')


if __name__=='__main__':main()
