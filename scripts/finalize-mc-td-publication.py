"""Record final 014h acceptance only after viewing the specified page captures."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014h'
BASE='e42501562ad4daa5e60f8ab17da461b892a42bc3'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,data):
    with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    target=P/'publication-validation-014h.json';assert not target.exists()
    checks=[('types','npm run check','Result (176 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 692'),('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 5910 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1384 pages'),('links','.venv/bin/python scripts/check-links.py','5974 display equations verified across 1454 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/mc-td.spec.ts','6 passed')]
    commands=[]
    for name,command,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==692 and coverage['actual']['articles']==1384
    stage=json.loads((P/'stage-validation-014h.json').read_text());assert stage['status']=='passed' and stage['formalTests']==99
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1532
    settings=json.loads((P/'settings-014h.json').read_text());screenshots=[]
    for topic in settings:
        for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
            name=f'aiwiki-014h-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name
            assert src.exists() and not dest.exists();shutil.copy2(src,dest);screenshots.append(str(dest.relative_to(R)))
    spec=importlib.util.spec_from_file_location('mc_td_preparer',R/'scripts/prepare-mc-td-publication.py')
    prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
    # Prior substantive bilingual review is explicit, topic-specific and retained verbatim.
    audit=(P/'source-evidence-014h-drafts.md').read_text()
    rows={line.split('|')[1].strip():[x.strip() for x in line.split('|')[2:4]] for line in audit.splitlines() if line.startswith('| ') and line.split('|')[1].strip() in settings}
    assert set(rows)==set(settings)
    quality={}
    for topic,row in settings.items():
        evidence={
            'independence': '六个不同问题：完整回报计数、一步自举、采样动作控制、多步更新时机、资格迹机制、有限lambda混合与离线等价；共享环境用于对照。',
            'technical_precision': prep.DETAILS[topic][1],
            'understandability': rows[topic][0],
            'engagement': rows[topic][1],
            'reproducibility': '原型48、实际MDX72、独立数学3、图12、联合87与正式99检查有重叠；六独立程序执行，无原型回退。数值、计数、矩阵、迹曲线及局部标尺核对。',
            'exercises': rows[topic][1],
            'bilingual': f"逐节观点、假设、数字、程序、四问答、引用完整对应；{row['formulas']}数学块字节一致。图的所有说明两语齐全。",
            'sources': 'source-evidence-014h.md和settings.sourceLocators记录本次实际核读位置；旧书Source精确复用，新增review采用2026-09-23实际页范围。四新Source已登记；工作稿不冒充2018终稿，TD1988只读首页范围，true-online算法和证明未实现或审查。',
            'visual': '本题中文手机、英文桌面、中文手机图三张最终页面截图实看；另两张选定独立图与六响应式组合。不声称整篇逐像素或其他浏览器验收。',
        }
        quality[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ['en','zh']})
    write(P/'quality-review-014h.json',dict(date='2026-09-23',scope='Six substantive AI self-checks with final rendered pages; no independent human or whole-edition acceptance.',topics=quality))
    doc=R/'docs/research/014-mc-td-publication.md'
    with doc.open('x') as f:f.write("""# 014h：MC、TD与资格迹六题出版验收

2026-09-23，事实截点2026-09-04。新增蒙特卡洛强化学习、时序差分、SARSA、n步回报、资格迹、TD(lambda)六题十二篇；37公式对、24解释问答对、六原创程序、24SVG、四新来源和一精确复用来源。累计692题/1384正文、1532Sources、615Python+1Prolog，第14批42/50。

## 教学与研究

沿用三状态街机环境，每篇解决不同问题。手算轨迹区分首次访问3.06与每次访问2.53；两回合展示奖励传播；SARSA采样目标0.9与最大动作目标3.6可直接比较。n步文章区分固定表目标与在线更新时刻；资格迹展示重复访问后1.5184与1的差别；lambda文章推导有限尾权重和冻结表下前后向等价，计算普通在线反例。训练固定种子、独立评估、精确模型值各自标明用途。没有将单次有限运行写成收敛证明，或把状态值和动作值混用。

[研究记录](../../editorial/pending-014/source-evidence-014h.md)与[逐篇双语核查](../../editorial/pending-014/source-evidence-014h-drafts.md)保留实际读取范围：2014—2015教材工作稿、Silver两份2015讲义、Sutton1988论文PDF1—2、van Seijen与Sutton2014论文PDF1—3。四张源页实看；工作稿式7.1漏奖励因子已对照讲义核清，不传播排版错误。2015课程年份依据作者教学页，不混用2025上传路径。true-online论文后文算法、证明与实验未审查或实现。旧书Source精确复用，新增review写入此次页码。两GitHub固定版本只读已记README/许可范围，无复制或执行上游代码。

## 实际验收

48原型、72实际MDX、3独立数学、12图、87联合、99正式候选检查存在重叠。数学检查用Fraction和穷举有限路径核固定表偏差界及TD方差反例。隔离七项验证后冻结36payload，60候选文件与生产相同。全量5910算法、60Vitest、176类型文件和2KaTeX守卫通过；最终构建1384搜索正文、1454HTML，内部链接及5974显示公式通过。

六条双语E2E验证文章身份、公式、来源、别名与正文搜索、同题切换、先修跳转、键盘锚点、测验、复制回调和390/768/1536布局。18张最终页面截图实际查看，独立图36响应式组合通过，12张选定截图全部直接查看。插图前核全部浏览器输入SHA；图中零基线、矩阵色标、更新顺序与lambda局部坐标均有说明。Browser plugin not available，使用已有Chrome与仓库Playwright。4323预览复用，最终静态测试4325。复制回调使用替身；未重测共享收藏/进度或其他浏览器，不视为整版验收。

本轮发现014g独立图归档脚本误复制初版截图，原文章与最终文章验收图未受影响。保留旧证据，另建[纠错记录](014g-figure-evidence-correction.md)和正确截图包；12张修订后选定截图全部重新查看。没有用刷新旧哈希掩盖错误。本轮014h使用显式输入绑定与正确缓存目录，冻结后正文未修改。

[质量检查](../../editorial/pending-014/quality-review-014h.json)、[保全报告](../../editorial/pending-014/preservation-014h-publication.json)和[最终证据](../../editorial/pending-014/publication-validation-014h.json)绑定实际文件。全部为单AI作者自查，不冒充人工专家或独立同行评审。私有远端准确SHA及CI另核，空CI不等于通过。

## 后续

仍缺308题/616正文、200实质论文导读、配套深化和整版验收。下一组014i为本批剩余八题，先研究探索、老虎机及上下文反馈，再处理DQN、经验回放与目标网络；未研究条目不计成稿。任一已知账户窗口剩余≤20%时保存并暂停；本轮最近周余71%，五小时未返回。默认单代理，完整目标继续。
""")
    p=R/'README.md';text=p.read_text();assert text.count('686 个主题的 1,372 篇')==1;p.write_text(text.replace('686 个主题的 1,372 篇','692 个主题的 1,384 篇'))
    summary='第14批MC、TD与资格迹六题新增十二篇、37公式对、24问答对、4新来源、24SVG，本批42/50。99正式候选后冻结36payload；5910算法、60Vitest、176类型文件、1384索引、1454HTML/5974公式及六双语E2E通过，18最终页面截图实看。见[出版验收](research/014-mc-td-publication.md)。累计692题/1384正文，仍缺308题/616正文、200实质导读与配套深化；014g旧截图归档另有保全纠错。'
    p=R/'docs/PROGRESS.md';text=p.read_text();split=text.index('第14批强化学习基础六题');first=text[:split]
    for a,b in [('686','692'),('1,372','1,384'),('609','615'),('第14批36/50','第14批42/50')]:first=first.replace(a,b)
    p.write_text(first+summary+'\n\n'+text[split:])
    p=R/'docs/QA.md';p.write_text('# 2026-09-23：014h MC、TD与资格迹六题\n\n'+summary+'\n\n单AI自查，旧来源范围与来源排版错误有实际证据；014g独立图归档纠错保留旧记录并重看正确截图。\n\n---\n\n'+p.read_text())
    p=P/'NEXT.md';p.write_text("""# 014h六题出版验收完成；接续014i剩余八题

累计692题/1384正文、1532Sources、615Python+1Prolog，第14批42/50。新增十二篇、37公式对、24问答对、四新Source、一精确复用、24SVG；99正式候选后冻结36payload，60候选文件等于生产。5910算法、60Vitest、176类型文件、六双语E2E及18最终截图实看通过。见[验收](../../docs/research/014-mc-td-publication.md)。

禁止重跑014h configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014h-integrated.json与stage-validation-014h.json；最终publication-validation-014h.json。旧rl-draft-2015对象保持原样，新review含本次页范围。三项math_claims已独立纳入正式99；六实际MDX程序、图12与数学3有重叠计数，不当独立研究结论。单AI自查，上游未复制/执行，冻结后正文未修改。

本轮纠正014g独立图证据误归档：旧脚本错误指向initial且自比。正确包figure-evidence-014g-corrected、figure-evidence-correction-014g.json及研究纠错文档保留12张重看证据。旧正文/SVG及最终文章验收均未改变，旧错误记录保全。初次纠错器误判9张相同，未写结果即断言拒绝；原件/原因保留，后来全部12张实看，实际仅2张PNG相同。

基线e42501562ad4daa5e60f8ab17da461b892a42bc3；旧生产、来源、冻结、恢复payload保全，十二旧草稿只可逆插图。复用4323，最终静态4325。私有远端与准确SHA CI另核，空CI不是成功。

下一组[intake-014i.md](intake-014i.md)：exploration-exploitation、multi-armed-bandits、ucb、thompson-sampling、contextual-bandits、dqn、experience-replay、target-networks。当前仅规划，未新研究/程序/正文。还缺308题/616正文、200实质导读与配套深化/整版验收。默认单代理，完整目标继续；任一已知账户窗口余量≤20%保存并暂停，最近周余71%，五小时未知。

---

"""+p.read_text())
    subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-014','--group','014h','--output','editorial/pending-014/preservation-014h-publication.json'],cwd=R,check=True)
    files={Path(__file__),doc,P/'quality-review-014h.json',P/'preservation-014h-publication.json',P/'stage-validation-014h.json',P/'checkpoint-014h-integrated.json',P/'source-evidence-014h.md',P/'source-evidence-014h-drafts.md',P/'viewed-source-pages-014h.json',P/'figure-evidence-correction-014g.json',R/'docs/research/014g-figure-evidence-correction.md',R/'docs/coverage.json',R/'tests/e2e/mc-td.spec.ts'}
    files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    write(target,dict(status='passed',date='2026-09-23',topics=6,articles=12,pairedEquations=37,exercisePairs=24,newSources=4,exactSourceReuses=['rl-draft-2015'],svgFiles=24,formalCandidateTests=99,algorithmRegressionTests=5910,vitestTests=60,typeCheckedFiles=176,indexedArticles=1384,htmlPages=1454,displayEquations=5974,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,scope='Exact frozen candidates and final publication; 18 selected page captures actually viewed. Single AI author; no independent human or whole-edition acceptance. Private backup/CI checked separately.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)}))
    print('014h final publication recorded; complete 1000-topic goal remains active.')


if __name__=='__main__':main()
