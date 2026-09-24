"""One-shot 015d acceptance; run only after final checks and direct capture viewing."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015d'
BASE='14fb6eb52d971631f0acb0f9f3864e3854ef6c5d'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015d.json';assert not output.exists()
 commands=[]
 checks=[('types','npm run check','Result (188 files)'),('algorithms',"AIWIKI_015D_SEED_REPORT=editorial/pending-015/publication-evidence-015d/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6354 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 716'),('build','npm run build','Indexed 1432 pages'),('links','.venv/bin/python scripts/check-links.py','6270 display equations verified across 1502 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/model-planning.spec.ts','2 passed')]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(716,1432)
 stage=json.loads((P/'stage-validation-015d.json').read_text());assert stage['status']=='passed' and stage['formalTests']==42 and len(stage['candidateFiles'])==24
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1568
 codes={c for file in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',file.read_text(),re.S)};assert len(codes)==639
 settings=json.loads((P/'settings-015d.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015d-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page capture; no identity inferred from an SVG or a saved filename.'))
  observations[topic]=dict(screenshots=selected,observations='Localized article identity, reading layout and full mobile computed figure readable in selected captures, with no observed overlap or clipping. Not every paragraph or browser inspected.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Six selected final-page captures directly viewed. Other captured images are not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('planning_prep',R/'scripts/prepare-model-planning-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={'model-based-rl':'送货例引入转移估计，区分残差/模型误差/策略实际值；存活与未知动作两个可核反例，不把平均改善说成逐种子保证。','dyna':'三边链演示价值传播，再对照真实迷宫路线与两种预算；首次发现奖励时间相同和种子5反例解释有限任务结果。'}
 quality={}
 for topic,row in settings.items():
  dimensions=dict(independence='两题分别覆盖模型估计/使用与Dyna在线组合；没有重复主题或把翻译增加计数。',technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],reproducibility='21实际MDX数学/边界/全种子、12出版契约、9图形组成42正式候选，和全站6354有重叠，不相加计数。原型、正文、候选全种子与图形证据对应。',exercises='每题四种理解/手算/反例或边界/迁移题，逐项对照双语解释答案。',bilingual=f'六章节论点、假设、{row["formulas"]}显示公式、完整程序、全部实验数字、四问答与来源对应；公式代码引用自动一致，语义另逐节自查。',sources='三限范围来源：©2014/2015工作稿、MBPO会议指定页、固定GitHub指定代码段。非2018完成教材，1990原文不可得，未复现论文基准或执行/复制上游。',visual='本题中文手机、英文桌面和中文完整手机图三张最终截图实际查看；此前六响应式场景和三张选定图实看。初次英文手机标题裁切已保全并修正。复制回调使用替身；共享存储及其他浏览器未重测。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015d.json',dict(date='2026-09-23',scope='Two substantive AI self-checks and final rendered pages, not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-model-planning-publication.md'
 with doc.open('x') as f:f.write('''# 015d：模型式强化学习与Dyna出版验收

2026-09-23；事实截点2026-09-04。新增两题四篇、13公式对、8解释习题对、两原创标准库程序、8SVG、三限范围Source。累计716题/1432正文、1568Sources、639Python+1Prolog，第15批16/50。

## 内容与真实计算

model-based-rl从经验转移/奖励建立模型，用压缩残差检查数值规划，再独立推导固定策略L1误差界。原创生存与未覆盖动作反例说明一步误差和观测损失的限制；三状态例用独立2×2线性解评价已选策略，不把真实模型泄漏给规划。全部八种子、每对2/10/100生成式查询保留，4/2/0错误策略与均值改善不构成逐种子或一般样本量保证。极小负regret说明数值停止误差而不删除日志。

Dyna把直接Q更新、最后观测模型和两级随机规划连接成完整循环；真实终止与外部时间限制分开，探索/规划使用独立随机流。原创5×4迷宫同3000真实动作配0/15000/60000模型备份，独立BFS核最短10步，24设置完整保留。首次奖励时间相同，20规划并非每种子优于5；没有墙钟优势结论。Dyna-Q+仅解释真实时间bonus与未试动作初始化；新开墙为单步模型纠正测试，非完整变化环境训练复现。

[研究范围](../../editorial/pending-015/source-evidence-015d-partial.md)、[正文自查](../../editorial/pending-015/manuscript-review-015d.md)、[图文自查](../../editorial/pending-015/figure-review-015d.md)记录实际页段与限制。工作稿是©2014/2015版，非2018完成版；MBPO未核全部附录，1990原文未取得；固定项目未执行/复制。全部审查为单AI作者自查，非独立专家评审。

## 验证与失败保全

21数学/边界/真实采样、12出版契约、9图形共42正式候选检查；先前30检查与其和全站回归重叠，不相加。隔离正式路径七命令通过后冻结12payload，24候选文件与生产字节一致。候选全种子与绘图依据匹配。

6354算法检查、68Vitest、188类型文件和两KaTeX守卫通过；文案扫描、内容结构/引用/关系校验通过。最终构建索引1432正文，链接/公式检查覆盖1502HTML、6270显示公式。两条完整双语E2E覆盖身份、六章节、公式、来源、先修跳转、键盘锚点、测验、复制回调、同主题语言/锚点切换及MBRL/Dyna-Q与正文词搜索；390/768/1536的溢出、局部公式滚动和图资源切换通过。六张选定最终页面截图实际查看。

初次英文手机图标题越界，失败图片/脚本/图保留；缩短标题并修正概率轴标签后九项数值/几何与12响应式场景通过，六张新图逐张实看。预出版比较器曾因tuple与JSON list形式不同拒绝准备；保留失败，按等长递归比较修正，未放宽数值容差或改程序。所有英文间距前稿、插图前稿、四可逆插入块和原始运行均保留。

Browser plugin not available，使用已有Playwright与安装Chrome，复用已核cwd的4323，最终静态验收4325，不新增用户标签。复制回调用测试替身；未重测全部共享学习存储或全部浏览器，也未声称逐像素检查每段正文。

[候选证据](../../editorial/pending-015/stage-validation-015d.json)、[最终证据](../../editorial/pending-015/publication-validation-015d.json)、[质量表](../../editorial/pending-015/quality-review-015d.json)、[保全](../../editorial/pending-015/preservation-015d-publication.json)绑定真实检查范围。禁止重跑旧生成/拼稿/插图/出版脚本覆盖冻结版本。私有备份与准确SHA的CI另核，空CI列表不等于成功。

仍缺284题/568篇、200实质论文导读，以及配套深化与整版验收。下一组[MCTS、AlphaZero与MuZero](../../editorial/pending-015/intake-015e.md)目前仅规划，无新增核读或正文。
''')
 path=R/'README.md';text=path.read_text()
 for before,after in [('714 个主题的 1,428 篇','716 个主题的 1,432 篇'),('714 bilingual topics (1,428 locale articles)','716 bilingual topics (1,432 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 summary='第15批模型式强化学习与Dyna新增四篇、13公式对、8问答对、三来源和8SVG，本批16/50。42正式候选后冻结12payload；6354算法、68Vitest、188类型文件、1432索引、1502HTML/6270公式和两双语E2E通过，六张最终页面截图实看。见[出版验收](research/015-model-planning-publication.md)。累计716题/1432正文，仍缺284题/568正文、200实质导读与配套深化；接续MCTS/AlphaZero/MuZero。'
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批DDPG、TD3、最大熵强化学习与SAC新增');head=old[:i]
 for before,after in [('714','716'),('1,428','1,432'),('637','639'),('第15批14/50','第15批16/50')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-23：015d模型规划两题出版验收，第15批16/50\n\n'+summary+'\n\n单AI自查；publication-validation-015d为本次最终记录，旧draft/integrated/stage各对应其时输入，非整版验收。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text('''# 015d两题出版验收完成；接着研究MCTS、AlphaZero、MuZero

累计716题/1432正文、1568Sources、639Python+1Prolog，第15批16/50。新增四篇、13公式对、8问答对、三Source与8SVG；42正式候选通过，冻结12payload，24候选文件与生产完全一致。6354算法、68Vitest、188类型文件、两双语E2E通过，六张最终页面截图已实看。见[验收](../../docs/research/015-model-planning-publication.md)。

当前权威记录publication-validation-015d.json；旧initial/drafts/integrated/stage各自保存历史范围，不能冒充变化后文件验证。禁止重跑configure/assemble/refine/integrate/prepare/publish/finalize覆盖015d冻结稿。英文标题裁切、tuple/list比较失败及修复、正文英语间距、四处可逆插图、全种子均保留。审查均为单AI作者，不是独立专家。

模型篇区分生成式查询与在线轨迹、求解/模型/策略误差；Dyna保留同真实预算不同模拟成本、首次发现奖励相同与非逐种子单调结果。工作稿©2014/2015非2018版，1990原文未取得，MBPO与固定源码只核记录范围，无论文基准复现。

下一组[intake-015e.md](intake-015e.md)为mcts、alphazero、muzero，仅问题规划，尚无本组三题新核读或正文；world-models随后。仍缺284题/568正文、200实质导读和配套深化/整版验收，全目标active，默认单代理。最新已知周余39%，另一窗口未知；任一已知窗口≤20%保存暂停。复用4323，最终静态4325，不加用户标签。

保全基线14fb6eb52d971631f0acb0f9f3864e3854ef6c5d（正文备份准确私有SHA，CI为空列表）；本出版增量远端/PRIVATE/准确SHA CI另核，空列表不是成功。

---

'''+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015d','--output','editorial/pending-015/preservation-015d-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015d.json',P/'preservation-015d-publication.json',P/'stage-validation-015d.json',P/'checkpoint-015d-integrated.json',P/'source-evidence-015d-partial.md',P/'manuscript-review-015d.md',P/'figure-review-015d.md',R/'docs/coverage.json',R/'tests/e2e/model-planning.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-23',topics=2,articles=4,pairedEquations=13,exercisePairs=8,newSources=3,svgFiles=8,formalCandidateTests=42,algorithmRegressionTests=6354,vitestTests=68,typeCheckedFiles=188,indexedArticles=1432,htmlPages=1502,displayEquations=6270,bilingualE2EFlows=2,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidates and final publication; six selected final-page captures directly viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Two bilingual topics accepted;716/1000 total;batch015 at16/50 in recorded scope.')
if __name__=='__main__':main()
