"""Record final 015a acceptance only after actual final-page capture inspection."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil
import subprocess

R=Path(__file__).resolve().parents[1]
P=R/'editorial/pending-015'
E=P/'publication-evidence-015a'
BASE='b36f7757f70b53b0b37a09d5a87637c8b880578b'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,data):
    with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    output=P/'publication-validation-015a.json';assert not output.exists()
    checks=[('types','npm run check','Result (179 files)'),
            ('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 704'),
            ('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6141 tests'),
            ('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),
            ('build','npm run build','Indexed 1408 pages'),
            ('links','.venv/bin/python scripts/check-links.py','6124 display equations verified across 1478 HTML pages'),
            ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/dqn-extensions.spec.ts','4 passed')]
    commands=[]
    for name,cmd,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    assert (E/'algorithms.txt').read_text().rstrip().endswith('OK')
    coverage=json.loads((R/'docs/coverage.json').read_text())
    assert coverage['actual']['bilingualTopics']==704 and coverage['actual']['articles']==1408
    stage=json.loads((P/'stage-validation-015a.json').read_text())
    assert stage['status']=='passed' and stage['formalTests']==80 and len(stage['candidateFiles'])==42
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',
        "import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True))
    assert count==1547
    settings=json.loads((P/'settings-015a.json').read_text())
    captures=[]
    for topic in settings:
        for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
            name=f'aiwiki-015a-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
            assert src.is_file() and not dst.exists()
            shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
    spec=importlib.util.spec_from_file_location('extension_preparer',R/'scripts/prepare-dqn-extension-publication.py')
    prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
    teaching={
        'double-dqn':'从两个无偏噪声取max过渡到选择/评价分离；精确独立估计可能低估，实际八种子两方法均值相同且四次失败。',
        'dueling-dqn':'V2/raw[1,2,3]逐步中心化；46参数反传、原始平移自由度、单动作退化与九个固定监督答案对应。',
        'prioritized-replay':'三条记录将优先级、概率、IS权重、归一化和最终梯度期望串起；树边界、重复最后值和覆盖均可核对。',
        'distributional-rl':'同均值不同方差引入回报分布，五原子投影保质量但改方差，支持上限与熵下界可手算。',
    }
    quality={}
    for topic,row in settings.items():
        evidence=dict(independence='四题分别处理目标选择、价值表示、采样分布和回报预测；相邻分工明确，主实现范围如实说明。',
                      technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],
                      reproducibility='42原型、58实际MDX、14图、72联合及80正式候选有重叠，不相加冒充独立覆盖；正式测试无原型回退，另有精确分数手算。',
                      exercises='manuscript-review-015a.md逐题核四组问题/解释答案，涵盖手算、反例、边界或设计选择，保留假设和失败结果。',
                      bilingual=f'六节逐一对照论点、假设、数字、完整代码、四问答及引用；{row["formulas"]}显示公式块完全对应。',
                      sources='六项原论文按精确版本和页段读取；GitHub Dopamine固定提交仅参考对应源码与限范围许可段，未复制或执行上游。不把原作者实验当本项目复现。',
                      visual='本题中文手机、英文桌面、中文手机图三张最终页面截图实际查看；隔离图两张当前选定截图已看，六响应式场景通过。未声称所有浏览器或整篇逐像素检查。')
        quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',
                           qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},
                           files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ['en','zh']})
    write(P/'quality-review-015a.json',dict(date='2026-09-23',scope='Four substantive AI self-checks plus final rendered pages; not whole-edition acceptance.',topics=quality))
    doc=R/'docs/research/015-dqn-extension-publication.md'
    with doc.open('x') as f:
        f.write('''# 015a：四种DQN扩展出版验收

2026-09-23；事实截点2026-09-04。新增四题八篇、25公式对、16解释习题对、四原创程序、16SVG、六有范围Source。累计704题/1408正文、1547Sources、627Python+1Prolog，第15批4/50。

## 内容与来源

Double DQN分开动作选择与评价：精确噪声枚举揭示高估及双估计低估，真实四状态控制保留八种子四成功四失败，两方法平均回报同为0.4645。Dueling逐步推导均值中心化和共享反传，说明V为Q算术均值、raw优势仍有平移自由度；九目标拟合不冒充RL速度。优先回放把原始优先级、概率、IS权重分开，核固定缓存均匀梯度与最大归一化缩放、树半开边界和重复/覆盖协议。回报分布用五原子投影展示均值、方差、端点质量和支持截断，不冒充参数后验或完整C51智能体。

[研究](../../editorial/pending-015/source-evidence-015a.md)、[原型](../../editorial/pending-015/prototype-review-015a.md)、[逐题双语自查](../../editorial/pending-015/manuscript-review-015a.md)说明实际范围。Double Q2010、Double DQN2015v3、Dueling2016、PER2016v4、Categorical2017和Rainbow2017v1分别登记；理论前提、版本时间、实际核读与未核成绩表/证明分开。固定Dopamine提交只读指定README/许可段及完整sum-tree，不复制或执行上游。所有审校均为单AI作者自查，非独立人工评审。

## 验证范围

42原型、58实际MDX、14图形、72联合及80正式候选检查有重叠，不把它们相加作为独立覆盖。八项隔离检查通过后冻结24payload；42候选文件与生产字节一致。全量6141算法、60Vitest、179类型文件及2KaTeX守卫通过；构建索引1408正文，链接/公式检查覆盖1478HTML和6124显示公式。

四条双语E2E核身份、公式、来源、别名与正文搜索、同题语言切换、先修跳转、键盘锚点、知识检查、代码复制回调及390/768/1536布局。12张最终页面截图实际查看，隔离图24当前场景与8张选定截图已核。Browser plugin not available，沿用仓库Playwright与已安装Chrome；现有开发预览4323，最终静态检查4325。复制回调使用替身；本次未重测共享收藏/进度或其他浏览器，这些检查也不替代整版验收。

原型先前失败日志和数值边界修正完整保留；正文的随机选表措辞、激活/投影工作空间与支持选择习题补充均有前版。Dueling图明确拟合Q并扩大颜色范围以容纳实际略大于4的预测；PER表明确为抽样概率。两组未变图保留实际看过的初次捕获，两组改图使用新捕获，不凭SVG相等推断PNG身份。八处图文插入可逆，冻结后正文未改。[最终记录](../../editorial/pending-015/publication-validation-015a.json)、[质量表](../../editorial/pending-015/quality-review-015a.json)、[保全](../../editorial/pending-015/preservation-015a-publication.json)绑定证据。

私有备份和准确SHA的CI状态另核；分支没有运行记录不算CI成功。仍缺296题/592正文、200实质论文导读及配套深化/整版验收。下一组六题为policy-gradients、reinforce、actor-critic、advantage-estimation、trpo、ppo，见[问题规划](../../editorial/pending-015/intake-015b.md)；尚未宣称已研究或成稿。
''')
    path=R/'README.md';old=path.read_text();assert old.count('700 个主题的 1,400 篇')==1
    path.write_text(old.replace('700 个主题的 1,400 篇','704 个主题的 1,408 篇'))
    summary='第15批Double DQN、Dueling、优先回放与回报分布新增八篇、25公式对、16问答对、6新来源和16SVG，本批4/50。80正式候选后冻结24payload；6141算法、60Vitest、179类型文件、1408索引、1478HTML/6124公式及四双语E2E通过，12张最终页面截图实看。见[出版验收](research/015-dqn-extension-publication.md)。累计704题/1408正文，仍缺296题/592正文、200实质导读与配套深化；接续策略梯度与信任域六题。'
    path=R/'docs/PROGRESS.md';old=path.read_text();split=old.index('第14批DQN、经验回放、目标网络新增')
    first=old[:split]
    for a,b in [('700','704'),('1,400','1,408'),('623','627'),('第14批50/50','第14批50/50，第15批4/50')]:first=first.replace(a,b)
    path.write_text(first+summary+'\n\n'+old[split:])
    path=R/'docs/QA.md';path.write_text('# 2026-09-23：015a四题出版验收，第15批4/50\n\n'+summary+'\n\n单AI自查；不同教学实验的作用范围保留，不把局部验证当整版完成。\n\n---\n\n'+path.read_text())
    path=P/'NEXT.md';path.write_text('''# 015a四题出版验收完成；第15批4/50

累计704题/1408正文、1547Sources、627Python+1Prolog。新增八篇、25公式对、16问答对、六Source、16SVG；80正式候选通过后冻结24payload、42候选文件与生产一致。6141算法、60Vitest、179类型文件、四双语E2E和12最终截图实看通过。见[验收](../../docs/research/015-dqn-extension-publication.md)。

禁止重跑015a配置、拼稿、修稿、插图、prepare或publish覆盖冻结稿。当前最终publication-validation-015a.json；旧draft/preflight/integrated/stage各自对应当时输入。所有失败、正文修订、图修订、原稿与旧截图保留。Double控制实验未见平均提升；Dueling监督拟合、PER缓存算术、五原子投影不冒充完整基准。所有检查是单AI自查。

保全基线b36f7757f70b53b0b37a09d5a87637c8b880578b为插图前版本；生产应用前HEAD为6135ee08b7320bdd1dc92035909318b26e4d963b。旧JSON对象保留，TS只增加条目，八篇草稿仅可逆插图；24冻结payload不可覆盖。私有准确SHA与CI另核，空CI不是成功。复用4323，最终静态4325。

下一组六题见[intake-015b.md](intake-015b.md)：policy-gradients、reinforce、actor-critic、advantage-estimation、trpo、ppo。仍缺296题/592正文、200实质导读及配套深化和整版验收，完整目标继续。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余55%，另一窗口未知。

---

'''+path.read_text())
    subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,
                    '--pending','editorial/pending-015','--group','015a','--output','editorial/pending-015/preservation-015a-publication.json'],cwd=R,check=True)
    files={Path(__file__),doc,P/'quality-review-015a.json',P/'preservation-015a-publication.json',P/'stage-validation-015a.json',
           P/'checkpoint-015a-integrated.json',P/'source-evidence-015a.md',P/'manuscript-review-015a.md',R/'docs/coverage.json',R/'tests/e2e/dqn-extensions.spec.ts'}
    files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    write(output,dict(status='passed',date='2026-09-23',topics=4,articles=8,pairedEquations=25,exercisePairs=16,newSources=6,svgFiles=16,
                      formalCandidateTests=80,algorithmRegressionTests=6141,vitestTests=60,typeCheckedFiles=179,indexedArticles=1408,
                      htmlPages=1478,displayEquations=6124,bilingualE2EFlows=4,viewedPageScreenshots=captures,commands=commands,
                      scope='Exact frozen candidates and final publication;12 selected final page captures actually viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',
                      files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
    print('Four bilingual topics accepted;704/1000 total, batch015 at4/50 in recorded scope.')


if __name__=='__main__':main()
