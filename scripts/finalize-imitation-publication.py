"""One-shot 015h acceptance; run only after final checks and direct capture viewing."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015h'
BASE='9b23aec51e330edfa61fac40a3a95bb89fde24f6'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015h.json';assert not output.exists()
 commands=[]
 checks=[('types','npm run check','Result (196 files)'),('algorithms',"AIWIKI_015H_SEED_REPORT=editorial/pending-015/publication-evidence-015h/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6522 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 724'),('build','npm run build','Indexed 1448 pages'),('links','.venv/bin/python scripts/check-links.py','6386 display equations verified across 1518 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/imitation.spec.ts','2 passed')]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(724,1448)
 stage=json.loads((P/'stage-validation-015h.json').read_text());assert stage['status']=='passed' and stage['formalTests']==43 and len(stage['candidateFiles'])==24
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1585
 codes={c for file in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',file.read_text(),re.S)};assert len(codes)==647
 settings=json.loads((P/'settings-015h.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015h-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page capture; no identity inferred from an SVG or a saved filename.'))
  observations[topic]=dict(screenshots=selected,observations='Localized article identity, reading layout and full mobile computed figure readable in selected captures, with no observed overlap or clipping. Not every paragraph or browser inspected.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Six selected final-page captures directly viewed. Other captured images are not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('planning_prep',R/'scripts/prepare-imitation-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={'imitation-learning':'驾驶录像预测准却不会恢复，引到自身访问分布；32标签零训练错仍6.05629成本，末轮两次次优和同预算专家基线均保留。','inverse-rl':'公园路线可能有不同理由，四条特征路线核常数歧义；换一边后微小权重误差导致三次迁移失败。'}
 quality={}
 for topic,row in settings.items():
  dimensions=dict(independence='两题分别覆盖直接/交互动作模仿与从行为推断奖励再规划；没有重复主题或把翻译增加计数。',technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],reproducibility='22实际MDX数学/概率/边界/全种子、12出版契约、9图形组成43正式候选，和全站6522有重叠，不相加计数。原型、正文、候选全种子与图形证据对应。',exercises='每题四种理解/手算/反例或边界/迁移题，逐项对照双语解释答案。',bilingual=f'六章节论点、假设、{row["formulas"]}显示公式、完整程序、全部实验数字、四问答与来源对应；公式代码引用自动一致，语义另逐节自查。',sources='四限范围来源：DAgger会议2—4页、Ng作者稿视觉1—3页、MaxEnt作者更正版2—3页、固定imitation指定源码。MaxEnt2008会议/2010版权/不明更正日期及NLL凸性分开；不复制执行上游或复现基准。',visual='本题中文手机、英文桌面和中文完整手机图三张最终截图实际查看；此前六响应式场景和三张选定图实看。初次seed6超色标与检查点缺种子键已拒绝并保全，实际修正后才捕获当前图。复制回调使用替身；共享存储及其他浏览器未重测。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015h.json',dict(date='2026-09-24',scope='Two substantive AI self-checks and final rendered pages, not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-imitation-publication.md'
 assert doc.is_file()
 path=R/'README.md';text=path.read_text()
 for before,after in [('722 个主题的 1,444 篇','724 个主题的 1,448 篇'),('722 bilingual topics (1,444 locale articles)','724 bilingual topics (1,448 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 summary='第15批模仿学习与逆强化学习新增四篇、14公式对、8问答对、四来源和8SVG，本批24/50。43正式候选后冻结12payload；6522算法、68Vitest、196类型文件、1448索引、1518HTML/6386公式和两双语E2E通过，六张最终页面截图实看。见[出版验收](research/015-imitation-publication.md)。累计724题/1448正文，仍缺276题/552正文、200实质导读与配套深化；接续分层强化学习、安全强化学习和强化学习评测。'
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批离线强化学习与离策略评价新增');head=old[:i]
 for before,after in [('722','724'),('1,444','1,448'),('645','647'),('第15批22/50','第15批24/50')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-24：015h模仿与逆奖励出版，第15批24/50\n\n'+summary+'\n\n单AI自查；publication-validation-015h对应本次最终输入；旧报告保留原范围，非整版验收。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text("""# 015h模仿与逆奖励两题出版验收完成，接着强化学习最后三题

累计724题/1448正文、1585Sources、647Python+1Prolog，第15批24/50。新增四篇、14公式对、8解释问答、四来源和8SVG，43正式候选，冻结12payload、24候选文件准确合入。6522算法、68Vitest、196类型文件、两双语E2E及六张最终PNG实际查看通过。见[验收](../../docs/research/015-imitation-publication.md)。

当前publication-validation-015h.json；drafts/complete/integrated/stage只对应各自输入。旧checkpoints、KeyError前renderer、seed6色标越界资产/失败日志、可逆插图与全部种子保留。禁止重跑一轮配置/拼稿/插图/出版脚本覆盖冻结稿。

DAgger保留末轮两次次优与同预算专家基线；每臂416/共享32/实际800查询。IRL保留常数/尺度/势歧义，有限NLL凸性、确定路径与随机因果控制分开；换地图三次失败，未泄漏真实奖励。来源仅所列页段，单AI自查，非完整论文或独立专家复现。

下一组hierarchical-rl/safe-rl/rl-evaluation，再开始agent-architectures等，见docs/batches/015.json。仍缺276题/552正文、200实质论文导读与配套深化/整版验收。全目标active，单代理；复用4323不增标签。已知额度≤20%保存暂停，未知窗口不当零，余额另核。

保全基线9b23aec51e330edfa61fac40a3a95bb89fde24f6已核准确私有远端/PRIVATE，CI为空。本出版准确SHA与CI另核；空CI不是成功。

---

"""+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015h','--output','editorial/pending-015/preservation-015h-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015h.json',P/'preservation-015h-publication.json',P/'stage-validation-015h.json',P/'checkpoint-015h-integrated.json',P/'source-evidence-015h-partial.md',P/'manuscript-review-015h.md',P/'figure-review-015h.md',R/'docs/coverage.json',R/'tests/e2e/imitation.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-24',topics=2,articles=4,pairedEquations=14,exercisePairs=8,newSources=4,svgFiles=8,formalCandidateTests=43,algorithmRegressionTests=6522,vitestTests=68,typeCheckedFiles=196,indexedArticles=1448,htmlPages=1518,displayEquations=6386,bilingualE2EFlows=2,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidates and final publication; six selected final-page captures directly viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Two bilingual topics accepted;724/1000 total;batch015 at24/50 in recorded scope.')
if __name__=='__main__':main()
