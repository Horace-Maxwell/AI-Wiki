"""Record 015b publication only after final checks and actual screenshot viewing."""
from pathlib import Path
import hashlib,importlib.util,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015b'
BASE='bad8cb27a1dfa34ee9d5e6d1b915e11ce9e29766'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,data):
 with p.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
 output=P/'publication-validation-015b.json';assert not output.exists()
 checks=[('types','npm run check','Result (180 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 710'),
 ('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6252 tests'),('vitest','npm test','60 passed'),
 ('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1420 pages'),
 ('links','.venv/bin/python scripts/check-links.py','6194 display equations verified across 1490 HTML pages'),
 ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/policy-optimization.spec.ts','6 passed')]
 commands=[]
 for name,cmd,marker in checks:
  path=E/(name+'.txt');assert marker in path.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==710 and coverage['actual']['articles']==1420
 stage=json.loads((P/'stage-validation-015b.json').read_text());assert stage['status']=='passed' and stage['formalTests']==111 and len(stage['candidateFiles'])==60
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1556
 settings=json.loads((P/'settings-015b.json').read_text());captures=[]
 for topic in settings:
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015b-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
 spec=importlib.util.spec_from_file_location('policy_prep',R/'scripts/prepare-policy-optimization-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={
  'policy-gradients':'四条路线、零参数符号与折扣曲线串起log导数、时间权重和访问量，有限差分检查同一目标。',
  'reinforce':'单步Bernoulli基线方差反例和完整两步采样分开；最优标量基线含score平方权重，不只背V基线。',
  'actor-critic':'先从延迟奖励解释评论家用途，再拆当前基线误差与动作相关下一值误差；终止/截断手算和全部种子透明。',
  'advantage-estimation':'三步望远镜、有限末值和双掩码让读者能手算递推并发现跨重置泄漏。',
  'trpo':'从策略分布变化到Fisher求解，再看真实KL回溯；独立稀有状态例说明平均约束不是最大约束。',
  'ppo':'正负优势分段图解释min和梯度，大步overshoot及不回滚早停反例检验概率硬限界误解。'}
 quality={}
 for topic,row in settings.items():
  evidence=dict(independence='六题各有独立推导/算法任务；共享小环境用于可比核算，未将目录、翻译或重复主题增计。',
   technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],
   reproducibility='59实际MDX、16图、75联合及111正式候选检查有重叠，不相加冒充独立覆盖；六程序来自实际文章，另有精确分数手算。',
   exercises='每题四道有解释答案的问题，含理解、手算、边界/反例及迁移；manuscript-review-015b.md逐题核对条件和双语语义。',
   bilingual=f'六节论证、目标约定、数字、程序、四问答及引用对应；{row["formulas"]}个显示公式块完全一致。',
   sources='六篇原论文限定版本和读取页段，Spinning Up固定提交的推导、TRPO和PPO分开记范围；九项Source。未执行或复制上游，不将原作者基准当本项目结果。',
   visual='本题中文手机、英文桌面、中文手机图三张最终页面截图实际查看；另有六响应式图场景及两张当前选定隔离图实看。非整篇逐像素或所有浏览器验收。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},
    files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015b.json',dict(date='2026-09-23',scope='Six substantive AI self-checks plus final rendered pages; not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-policy-optimization-publication.md'
 with doc.open('x') as f:f.write('''# 015b：策略梯度与信任域六题出版验收

2026-09-23；事实截点2026-09-04。新增六题十二篇、35公式对、24解释习题对、六个原创标准库程序、24SVG、九项限范围Source。累计710题/1420正文、1556Sources、633Python+1Prolog，第15批10/50。

## 实质内容

策略梯度用四轨迹同时核score、有限差分和因果reward-to-go，保留外层折扣与访问量归一化约定。REINFORCE将冻结基线的批次训练与p=.8的精确方差反例分开，保留两组各八种子，不宣称学习基线必然更好。Actor–Critic解释评论家误差进入演员的路径，区分错误当前基线和错误下一值，八种子回报高仍如实报告状态值误差。

GAE从k步望远镜推到有限残差递推，分别处理自举与迹的边界；TRPO精确上下文bandit演示old||new KL、Fisher乘法、CG与回溯，平均KL不承诺逐状态界。PPO按正负优势展开剪切，真实采样单步老虎机与大步越界反例明确分工，不把剪切或早停当硬约束。

[研究及范围](../../editorial/pending-015/source-evidence-015b.md)、[双语自查](../../editorial/pending-015/manuscript-review-015b.md)、[图文检查](../../editorial/pending-015/checkpoint-015b-integrated.json)记录实际方法。六篇原论文各有精确版本/页段；GAE会议年份与所选v6字节年份分开，PPO有限和笔误通过原页和独立展开核实。Spinning Up固定提交只读指定文档/源码，不执行或复制；论文的理论条件、实际算法和教学简化不能互相冒充。全部为单AI作者自查，非独立人工评审。

## 验证

59实际MDX、16图形、75联合、111正式候选以及七研究算术探针有重叠，不相加虚增覆盖。八项隔离检查通过后冻结36payload；60候选文件与生产匹配。6252算法、60Vitest、180类型文件及两KaTeX守卫通过；构建索引1420正文，链接/公式检查覆盖1490HTML与6194显示公式。

六条双语E2E核页面身份、公式、来源、别名和正文搜索、同题语言切换、先修跳转、键盘锚点、知识检查、代码复制回调，以及390/768/1536布局。18张最终页面截图直接实看；隔离图36当前响应式场景及12当前选定捕获已看。Browser plugin not available，使用仓库Playwright和安装Chrome，复用开发预览4323，最终静态验收4325。复制回调用替身；本次未重测共享收藏/进度或其他浏览器，不代替整版验收。

## 保全及剩余工作

所有配置/元数据失败、初稿与修订保留。图初次轴范围不足在写文件前被拒；实看后调整PG刻度、解释方差舍入残差、明确独立零参数偏差例，并缩短中文说明避免标点孤行。当前选定捕获都实际看过，不凭SVG相同推断PNG身份。十二处插图可逆，正文公式代码未改；冻结后不重写旧payload。README英文旧535题计数一并按生成报告修正。

页面观察还发现六篇英文的部分引用标签紧跟句号（例如`rule.Policy-gradient derivation`），以及少量正文数组前间距偏紧；链接、文本内容和计算不受影响。此项排版余项未修，须在整版验收前处理，并保全冻结原稿；本次页面检查通过只覆盖上述功能、溢出和图形条件，不代表所有排版细节已完善。

[最终记录](../../editorial/pending-015/publication-validation-015b.json)、[质量表](../../editorial/pending-015/quality-review-015b.json)、[保全](../../editorial/pending-015/preservation-015b-publication.json)绑定文件和证据。私有备份及准确SHA的CI另核；空运行列表不是成功。仍缺290题/580正文、200实质论文导读及配套深化/整版验收。下一组[连续动作与最大熵四题](../../editorial/pending-015/intake-015c.md)仅有问题规划，尚未核读或写作。
''')
 path=R/'README.md';old=path.read_text();assert old.count('704 个主题的 1,408 篇')==1
 old=old.replace('704 个主题的 1,408 篇','710 个主题的 1,420 篇')
 assert old.count('535 bilingual topics (1,070 locale articles)')==1
 path.write_text(old.replace('535 bilingual topics (1,070 locale articles)','710 bilingual topics (1,420 locale articles)'))
 summary='第15批策略梯度、REINFORCE、Actor–Critic、GAE、TRPO与PPO新增十二篇、35公式对、24问答对、9新来源和24SVG，本批10/50。111正式候选后冻结36payload；6252算法、60Vitest、180类型文件、1420索引、1490HTML/6194公式及六双语E2E通过，18张最终页面截图实看。见[出版验收](research/015-policy-optimization-publication.md)。累计710题/1420正文，仍缺290题/580正文、200实质导读与配套深化；接续连续动作与最大熵四题。'
 path=R/'docs/PROGRESS.md';old=path.read_text();split=old.index('第15批Double DQN、Dueling、优先回放与回报分布新增')
 first=old[:split]
 for before,after in [('704','710'),('1,408','1,420'),('627','633'),('第15批4/50','第15批10/50')]:first=first.replace(before,after)
 path.write_text(first+summary+'\n\n'+old[split:])
 path=R/'docs/QA.md';path.write_text('# 2026-09-23：015b策略优化六题出版验收，第15批10/50\n\n'+summary+'\n\n单AI作者自查；原论文、完整实现与小教学模型边界分开，未作整版完成主张。\n\n---\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text('''# 015b六题出版验收完成；第15批10/50

累计710题/1420正文、1556Sources、633Python+1Prolog。新增十二篇、35公式对、24问答对、九Source、24SVG。111正式候选后冻结36payload，60候选文件与生产一致；6252算法、60Vitest、180类型文件、六双语E2E及18最终页面截图实看通过。见[验收](../../docs/research/015-policy-optimization-publication.md)。

禁止重跑015b configure/assemble/refine/integrate/prepare/publish覆盖已冻结稿。publication-validation-015b.json对应本次最终验收；旧initial/reviewed/drafts/integrated/stage分别保留其当时输入，不能拿历史报告冒充当前SHA。所有失败、原稿与图形修订/旧截图保留，十二处插图可逆。所有检查为单AI自查，未冒称人工或独立评审。

REINFORCE与Actor–Critic是两步游戏，GAE是有限片段计算，TRPO是精确上下文bandit，PPO为真实采样单步bandit；全部种子与残差保留，不冒充控制基准或一般优越性证明。KL方向、目标折扣和基线/自举条件不得在后续摘要中省略。

已记录排版余项：六篇英文部分引用标签紧贴前句句号，少量数组前间距偏紧。下一轮先检查能否在MDX渲染阶段改善英文引用间距并验证，不盲改冻结正文；若改正文须走保全纠错流程。

下一组[intake-015c.md](intake-015c.md)：ddpg、td3、maximum-entropy-rl、sac，仅完成规划，尚未新研究或写稿。仍缺290题/580正文、200实质论文导读及配套深化/整版验收。全目标active，默认单代理。任一已知额度窗口剩余≤20%保存并暂停，最近周余49%，另一窗口未知。复用4323预览，最终静态4325。保全基线bad8cb27a1dfa34ee9d5e6d1b915e11ce9e29766，私有准确SHA与CI另核，空CI不是成功。

---

'''+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015b','--output','editorial/pending-015/preservation-015b-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015b.json',P/'preservation-015b-publication.json',P/'stage-validation-015b.json',P/'checkpoint-015b-integrated.json',P/'source-evidence-015b.md',P/'manuscript-review-015b.md',R/'docs/coverage.json',R/'tests/e2e/policy-optimization.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-23',topics=6,articles=12,pairedEquations=35,exercisePairs=24,newSources=9,svgFiles=24,
  formalCandidateTests=111,algorithmRegressionTests=6252,vitestTests=60,typeCheckedFiles=180,indexedArticles=1420,htmlPages=1490,displayEquations=6194,
  bilingualE2EFlows=6,viewedPageScreenshots=captures,commands=commands,
  scope='Exact frozen candidates and final publication;18 selected final page captures actually viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',
  files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Six bilingual topics accepted;710/1000 total, batch015 at10/50 in recorded scope.')


if __name__=='__main__':main()
