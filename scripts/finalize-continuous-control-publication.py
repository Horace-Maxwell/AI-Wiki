"""Record 015c publication only after actual final checks and screenshot inspection."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015c'
BASE='879dff8a135ca74ed5727865f47dd90903e498d7'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
 output=P/'publication-validation-015c.json';assert not output.exists()
 checks=[('types','npm run check','Result (186 files)'),('algorithms',"AIWIKI_015C_SEED_REPORT=editorial/pending-015/publication-evidence-015c/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6312 tests'),
 ('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 714'),
 ('build','npm run build','Indexed 1428 pages'),('links','.venv/bin/python scripts/check-links.py','6244 display equations verified across 1498 HTML pages'),
 ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/continuous-control.spec.ts','4 passed')]
 commands=[]
 for name,cmd,marker in checks:
  path=E/(name+'.txt');assert marker in path.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==714 and coverage['actual']['articles']==1428
 stage=json.loads((P/'stage-validation-015c.json').read_text());assert stage['status']=='passed' and stage['formalTests']==60 and len(stage['candidateFiles'])==42
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1565
 codes={m for p in (R/'src/content/articles/zh').glob('*.mdx') for m in re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S)};assert len(codes)==637
 settings=json.loads((P/'settings-015c.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015c-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page capture, not inferred from a saved file or matching SVG.'))
  observations[topic]=dict(screenshots=selected,observations='Article identity, localized reading layout, paragraph/source labels and full mobile computed figure readable in selected captures. No observed overlap/clipping. Not a pixel-by-pixel inspection of every paragraph or all browsers.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Twelve selected final captures directly viewed; other captured images not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('control_prep',R/'scripts/prepare-continuous-control-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={
 'ddpg':'从连续旋钮到动作链式梯度；振荡反例说明小值误差不等于好导数。真实两步训练与DPG离策略分布反例分开。',
 'td3':'从两个都会高估的评论家出发，拆开两次裁剪和持久更新时钟；保留与DDPG几乎相同的回报，不预设优越性。',
 'maximum-entropy-rl':'两条路线引出熵价格，经拉格朗日与KL恒等式推到soft Bellman；明确软价值上升不是环境奖励上涨。',
 'sac':'按2018/后续版本追踪动作与价值；tanh密度、尺度Jacobian、温度方向和三评价量都有实际算术或数值检查。'}
 quality={}
 for topic,row in settings.items():
  evidence=dict(independence='四题分别覆盖确定性连续控制、TD3修正、最大熵目标和随机演员实现；共享环境用于核算，不将翻译或目录增计。',
  technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],
  reproducibility='26实际MDX数学/边界/训练及10图形检查均进入60正式候选；这些与全站6312项有重叠，不相加虚增。四原创程序有八种子或精确表格结果，正式候选全种子与图形记录一致。',
  exercises='四道理解、手算、边界/反例和迁移题均有解释答案；正文自查逐题对照双语的符号、数字和前提。',
  bilingual=f'六节论证、版本、假设、公式、代码、例子、四问答及引用对应；{row["formulas"]}显示公式完全一致。',
  sources='九项限范围Source；原论文版本/页段和固定Spinning Up代码记录真实读取范围。未复制或执行上游，不将作者基准当本项目复现。',
  visual='本题中文手机、英文桌面、中文完整手机图三张最终截图实际查看；另有六响应式图场景和两张选定图截图。复制回调使用测试替身；未重测所有共享学习存储功能或其他浏览器。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in evidence.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015c.json',dict(date='2026-09-23',scope='Four substantive AI self-checks and final rendered pages, not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-continuous-control-publication.md'
 with doc.open('x') as f:f.write('''# 015c：连续控制与最大熵四题出版验收

2026-09-23；事实截点2026-09-04。新增DDPG、TD3、最大熵强化学习、SAC四题八篇、25公式对、16解释习题对、四原创标准库程序、16SVG、九限范围Source。累计714题/1428正文、1565Sources、637Python+1Prolog，第15批14/50。

## 实质内容

DDPG区别确定性策略梯度理论与均匀回放代理，保留未归一化访问量、评论家动作导数条件和目标更新顺序。TD3拆开双Q最小值、两次裁剪和持久延迟时钟；共享回放的评论家不独立，最小值不是可信真值下界。两者在同一原创两步任务上平均回报均约1.899931，未显示有意义的性能差别。

最大熵篇从有限动作变分问题推导Boltzmann、log-sum-exp、KL差和软Bellman压缩，独立线性求值检查两状态迭代。SAC区分2018显式V与后续目标Q版本；tanh和尺度Jacobian、稳定密度、路径梯度、自动温度方向均有具体计算。小程序实际固定温度0.1，分开报告随机奖励、软回报和确定性网格评价，不冒称自动温度训练或机器人复现。

[原始研究](../../editorial/pending-015/source-evidence-015c-partial.md)、[方法续记](../../editorial/pending-015/source-evidence-015c-methods.md)、[双语自查](../../editorial/pending-015/manuscript-review-015c.md)、[图文自查](../../editorial/pending-015/figure-review-015c.md)保留已读页和固定代码范围。原页记号不一致处按相邻方程、独立推导与实现核对，不把下载缓存当已读全文。全部检查为单AI作者自查，非独立人工评审。

## 实际验证

26数学/边界/全种子训练、24出版契约、10图形共60正式候选检查；此前36联合检查与它们及全站回归重叠，不能相加制造独立总数。隔离目录使用正式生产MDX路径，七项候选命令通过后冻结24payload，42候选文件与合入字节一致。正式候选的全种子结果与插图所用记录一致。

6312算法检查、68Vitest、186类型文件和两KaTeX守卫通过；全站文案扫描与内容校验通过。最终构建索引1428篇，链接/公式检查覆盖1498HTML和6244显示公式。四条双语E2E检查页面身份、六章节、公式和来源、先修跳转、键盘锚点、知识检查、代码复制回调、同题语言切换，以及别名/缩写和正文搜索。390/768/1536布局、公式局部滚动与图形资源切换通过。

12张选定最终页面截图实际查看；另有24隔离图形响应式场景和八张选定原图实看。SAC表格三位有效数字在图注注明。Browser plugin not available，使用已有Playwright和安装Chrome；复用开发预览4323，最终构建静态验收4325，不新增用户标签。复制回调使用替身；没有将本批检查扩写成全部存储功能、全部浏览器或整篇逐像素审查。

## 保全与剩余工作

初始测试、英文间距修订、插图前稿、实际运行记录和所有图形证据保留。八处插图可逆，正文数学和代码不变；出版后不得重跑旧生成/插图/冻结脚本覆盖。本组未因失败删减检查或放宽阈值。训练是低维参数模型与已知有限表格，不是深度网络基准。

[正式候选](../../editorial/pending-015/stage-validation-015c.json)、[最终记录](../../editorial/pending-015/publication-validation-015c.json)、[质量表](../../editorial/pending-015/quality-review-015c.json)、[保全](../../editorial/pending-015/preservation-015c-publication.json)保存范围与SHA。私有备份和准确提交CI另核；当前分支的空CI列表不算成功。仍缺286题/572篇、200实质论文导读，以及配套深化和整版验收。下一组[模型式强化学习与Dyna](../../editorial/pending-015/intake-015d.md)仅为规划，尚未新核读或完成正文。
''')
 path=R/'README.md';text=path.read_text()
 for before,after in [('710 个主题的 1,420 篇','714 个主题的 1,428 篇'),('710 bilingual topics (1,420 locale articles)','714 bilingual topics (1,428 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 summary='第15批DDPG、TD3、最大熵强化学习与SAC新增八篇、25公式对、16問答对、九来源和16SVG，本批14/50。60正式候选后冻结24payload；6312算法、68Vitest、186类型文件、1428索引、1498HTML/6244公式及四双语E2E通过，12张最终页面截图实看。见[出版验收](research/015-continuous-control-publication.md)。累计714题/1428正文，仍缺286题/572正文、200实质导读与配套深化；接续模型式强化学习与Dyna。'
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批策略梯度、REINFORCE、Actor–Critic、GAE、TRPO与PPO新增');head=old[:i]
 for before,after in [('710','714'),('1,420','1,428'),('633','637'),('第15批10/50','第15批14/50')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-23：015c连续控制四题出版验收，第15批14/50\n\n'+summary+'\n\n单AI自查；当前最终证据是publication-validation-015c.json，旧draft/integrated/stage对应各自输入，不当作整版验收。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text('''# 015c四题出版验收完成；第15批14/50

累计714题/1428正文、1565Sources、637Python+1Prolog。新增八篇、25公式对、16问答对、九Source、16SVG；60正式候选后冻结24payload，42候选文件与生产一致。6312算法、68Vitest、186类型文件、四双语E2E和12张最终截图实际查看通过。见[验收](../../docs/research/015-continuous-control-publication.md)。

禁止重跑015c configure/assemble/refine/integrate/prepare/publish/finalize覆盖冻结稿。当前最终publication-validation-015c.json；旧draft/initial/integrated/stage保留各自输入，不能用于给变化后的文件刷新哈希。原稿、英语间距修改、测试修订、插入块与截图均保留。检查为单AI作者自查，非人工专家或独立评审。

DDPG/TD3在本低维两步任务中回报几乎相同；SAC固定温度、随机奖励/软回报/确定性评价不同，不能拿不同目标分数排名。最大熵程序是已知有限表格精确迭代。原论文读取范围、版本/记号问题与固定Spinning Up源码分别记录；未执行或复制上游，不冒充完整深度基准复现。

下一组[intake-015d.md](intake-015d.md)：model-based-rl、dyna。只完成问题规划，尚未新核读或写稿；其后继续mcts、alphazero、muzero、world-models。仍缺286题/572正文、200实质论文导读及配套深化/整版验收，全目标active。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余43%，另一窗口未知。复用4323，正式静态4325。保全基线879dff8a135ca74ed5727865f47dd90903e498d7；私有准确SHA与CI另核，空列表不是成功。

---

'''+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015c','--output','editorial/pending-015/preservation-015c-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015c.json',P/'preservation-015c-publication.json',P/'stage-validation-015c.json',P/'checkpoint-015c-integrated.json',P/'source-evidence-015c-partial.md',P/'source-evidence-015c-methods.md',P/'manuscript-review-015c.md',P/'figure-review-015c.md',R/'docs/coverage.json',R/'tests/e2e/continuous-control.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-23',topics=4,articles=8,pairedEquations=25,exercisePairs=16,newSources=9,svgFiles=16,formalCandidateTests=60,algorithmRegressionTests=6312,vitestTests=68,typeCheckedFiles=186,indexedArticles=1428,htmlPages=1498,displayEquations=6244,bilingualE2EFlows=4,viewedPageScreenshots=captures,commands=commands,
 scope='Exact frozen candidates and final publication;12selected final page captures actually viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Four bilingual topics accepted;714/1000 total; batch015 at14/50 in recorded scope.')

if __name__=='__main__':main()
