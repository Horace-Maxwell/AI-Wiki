"""One-shot 015g acceptance; run only after final checks and direct capture viewing."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015g'
BASE='6c4238d1a34444439667a57ca0e713fa57e958af'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015g.json';assert not output.exists()
 commands=[]
 checks=[('types','npm run check','Result (194 files)'),('algorithms',"AIWIKI_015G_SEED_REPORT=editorial/pending-015/publication-evidence-015g/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6479 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 722'),('build','npm run build','Indexed 1444 pages'),('links','.venv/bin/python scripts/check-links.py','6358 display equations verified across 1514 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/offline-evaluation.spec.ts','2 passed')]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(722,1444)
 stage=json.loads((P/'stage-validation-015g.json').read_text());assert stage['status']=='passed' and stage['formalTests']==42 and len(stage['candidateFiles'])==24
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1581
 codes={c for file in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',file.read_text(),re.S)};assert len(codes)==645
 settings=json.loads((P/'settings-015g.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015g-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page capture; no identity inferred from an SVG or a saved filename.'))
  observations[topic]=dict(screenshots=selected,observations='Localized article identity, reading layout and full mobile computed figure readable in selected captures, with no observed overlap or clipping. Not every paragraph or browser inspected.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Six selected final-page captures directly viewed. Other captured images are not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('planning_prep',R/'scripts/prepare-offline-evaluation-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={'offline-rl':'旧日志能拼出更好路线，但没有记录的奖励无法靠乐观初值查明；同日志两世界与强惩罚机会成本均有可算反例。','off-policy-evaluation':'从旧策略平均为什么不能代替新策略回报，连接37.333权重、ESS48仍缺动作、归一化和截断的偏差。'}
 quality={}
 for topic,row in settings.items():
  dimensions=dict(independence='两题分别覆盖固定数据学习策略与评价固定目标策略；没有重复主题或把翻译增加计数。',technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],reproducibility='21实际MDX数学/概率/边界/全种子、12出版契约、9图形组成42正式候选，和全站6479有重叠，不相加计数。原型、正文、候选全种子与图形证据对应。',exercises='每题四种理解/手算/反例或边界/迁移题，逐项对照双语解释答案。',bilingual=f'六章节论点、假设、{row["formulas"]}显示公式、完整程序、全部实验数字、四问答与来源对应；公式代码引用自动一致，语义另逐节自查。',sources='四限范围来源：离线RL教程v3指定页、CQL会议3—4页、固定作者QR-DQN/SAC代码段、Jiang/Li会议2—4页。未读全部附录，未复现基准或执行/复制上游；Dudik2011缓存不冒充核读。',visual='本题中文手机、英文桌面和中文完整手机图三张最终截图实际查看；此前六响应式场景和三张选定图实看。本组无图形失败或捕获后资产修改。复制回调使用替身；共享存储及其他浏览器未重测。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015g.json',dict(date='2026-09-24',scope='Two substantive AI self-checks and final rendered pages, not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-offline-evaluation-publication.md'
 assert doc.is_file()
 path=R/'README.md';text=path.read_text()
 for before,after in [('720 个主题的 1,440 篇','722 个主题的 1,444 篇'),('720 bilingual topics (1,440 locale articles)','722 bilingual topics (1,444 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 summary='第15批离线强化学习与离策略评价新增四篇、14公式对、8问答对、四来源和8SVG，本批22/50。42正式候选后冻结12payload；6479算法、68Vitest、194类型文件、1444索引、1514HTML/6358公式和两双语E2E通过，六张最终页面截图实看。见[出版验收](research/015-offline-evaluation-publication.md)。累计722题/1444正文，仍缺278题/556正文、200实质导读与配套深化；接续模仿学习与逆强化学习。'
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批世界模型新增');head=old[:i]
 for before,after in [('720','722'),('1,440','1,444'),('643','645'),('第15批20/50','第15批22/50'),('2026-09-06—2026-09-23','2026-09-06—2026-09-24')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-24：015g离线学习与评价出版，第15批22/50\n\n'+summary+'\n\n单AI自查；publication-validation-015g对应本次最终输入，旧draft/integrated/stage保存其时范围，非整版验收。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text("""# 015g离线学习与评价出版验收完成；继续模仿学习与逆强化学习

累计722题/1444正文、1581Sources、645Python+1Prolog，第15批22/50。新增四篇、14公式对、8解释问答、四限范围来源和8SVG；42正式候选，冻结12payload，24候选文件准确合入。6479算法、68Vitest、194类型文件、两双语E2E及六张最终页面PNG实看通过。见[验收](../../docs/research/015-offline-evaluation-publication.md)。

当前publication-validation-015g.json；旧draft/integrated/stage仅对应各自输入，禁止刷新哈希或重跑生成/插图/出版一轮脚本覆盖冻结稿。原型两阶段拓扑验证及OPE非零继续成本修订前版本/输出、全部种子、可逆插图保留。没有本组图形失败，不移植其他组失败记录。

CQL有限表格程序不是无条件保守保证；24设置保留零覆盖失败与过强惩罚机会成本。OPE五路径精确期望、独立Q拟合与评价、全部八种子保留；高ESS不证覆盖，DR不消除奖励噪声，归一化/截断带偏。四来源仅核source-evidence所列范围，不冒称完整论文复现。

下一组imitation-learning/inverse-rl，按docs/batches/015.json推进，再hierarchical-rl/safe-rl/rl-evaluation等。仍缺278题/556正文、200实质导读与配套深化/整版验收。全目标active，默认单代理，复用4323不增标签。任一已知额度≤20%保存暂停；另一窗口未知不当零，余额另核。

保全基线6c4238d1a34444439667a57ca0e713fa57e958af已核私有远端匹配/PRIVATE、CI为空；本出版准确SHA与CI另核，空CI不等于成功。

---

"""+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015g','--output','editorial/pending-015/preservation-015g-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015g.json',P/'preservation-015g-publication.json',P/'stage-validation-015g.json',P/'checkpoint-015g-integrated.json',P/'source-evidence-015g-partial.md',P/'manuscript-review-015g.md',P/'figure-review-015g.md',R/'docs/coverage.json',R/'tests/e2e/offline-evaluation.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-24',topics=2,articles=4,pairedEquations=14,exercisePairs=8,newSources=4,svgFiles=8,formalCandidateTests=42,algorithmRegressionTests=6479,vitestTests=68,typeCheckedFiles=194,indexedArticles=1444,htmlPages=1514,displayEquations=6358,bilingualE2EFlows=2,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidates and final publication; six selected final-page captures directly viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Two bilingual topics accepted;722/1000 total;batch015 at22/50 in recorded scope.')
if __name__=='__main__':main()
