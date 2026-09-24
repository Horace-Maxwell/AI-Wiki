"""One-shot 015i acceptance; run only after final checks and direct capture viewing."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015i'
BASE='a50df308076445243f4932e0c4df3001c8d6ad9b'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015i.json';assert not output.exists()
 commands=[]
 checks=[('types','npm run check','Result (198 files)'),('algorithms',"AIWIKI_015I_SEED_REPORT=editorial/pending-015/publication-evidence-015i/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6580 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 727'),('build','npm run build','Indexed 1454 pages'),('links','.venv/bin/python scripts/check-links.py','6428 display equations verified across 1524 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/rl-scope.spec.ts','3 passed')]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(727,1454)
 stage=json.loads((P/'stage-validation-015i.json').read_text());assert stage['status']=='passed' and stage['formalTests']==58 and len(stage['candidateFiles'])==33
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1591
 codes={c for file in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',file.read_text(),re.S)};assert len(codes)==650
 settings=json.loads((P/'settings-015i.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015i-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page capture; no identity inferred from an SVG or a saved filename.'))
  observations[topic]=dict(screenshots=selected,observations='Localized article identity, reading layout and full mobile computed figure readable in selected captures, with no observed overlap or clipping. Not every paragraph or browser inspected.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Nine selected final-page captures directly viewed. Other captured images are not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('planning_prep',R/'scripts/prepare-rl-scope-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={'hierarchical-rl':'从走廊导航区分一次技能调用和实际步数，保留绕路技能反例与随机持续时间折扣。','safe-rl':'用一次罕见事故解释期望成本和逐轨迹安全的区别，保留经验预算通过但真实超支的五个种子。','rl-evaluation':'同一数据均值和IQM排名反转，用四个训练结果各十回合解释独立单位，保留跨零区间。'}
 quality={}
 for topic,row in settings.items():
  dimensions=dict(independence='三题分别解释时间抽象、带成本决策和统计评价，未将翻译计为独立主题。',technical_precision=prep.DETAILS[topic][1],understandability=teaching[topic],engagement=teaching[topic],reproducibility='30数学/统计/边界、18出版契约、10图形组成58正式候选，与40集成及6580全站检查重叠，不能相加。全部40设置和正文输出保留。',exercises='每题四道理解、手算、反例或迁移题，逐项核双语答案。',bilingual='六章节论点、假设、每题七显示公式、完整程序、实验表、四问答及来源对应；公式代码引用自动一致，语义逐节自查。',sources='六来源只核source-evidence-015i-partial所列页段：Options、Option-Critic、CPO、安全RL综述、Statistical Precipice及固定rliable源码。未执行上游或复现基准。',visual='本题中文手机、英文桌面、中文完整手机图三张最终PNG实看；六响应式图场景及三选定图先前实看。本组无图形失败或捕获后修改；复制回调替身，共享存储及其他浏览器未重测。')
  quality[topic]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files={l:sha(R/f'src/content/articles/{l}/{topic}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015i.json',dict(date='2026-09-24',scope='Three substantive AI self-checks and final rendered pages, not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-rl-scope-publication.md'
 assert doc.is_file()
 path=R/'README.md';text=path.read_text()
 for before,after in [('724 个主题的 1,448 篇','727 个主题的 1,454 篇'),('724 bilingual topics (1,448 locale articles)','727 bilingual topics (1,454 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 summary='第15批层次强化学习、安全强化学习与强化学习评测新增六篇、21公式对、12问答对、六来源和12SVG，本批27/50。58正式候选后冻结18payload；6580算法、68Vitest、198类型文件、1454索引、1524HTML/6428公式和三双语E2E通过，九张最终页面截图实看。见[出版验收](research/015-rl-scope-publication.md)。累计727题/1454正文，仍缺273题/546正文、200实质导读与配套深化；接续智能体架构、ReAct与工具调用。'
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批模仿学习与逆强化学习新增');head=old[:i]
 for before,after in [('724','727'),('1,448','1,454'),('647','650'),('第15批24/50','第15批27/50')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-24：015i时间抽象、约束与评测出版，第15批27/50\n\n'+summary+'\n\n单AI自查；publication-validation-015i绑定本次最终输入，旧报告保留原范围，非整版验收。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text("""# 015i强化学习最后三题出版验收完成，接着智能体

累计727题/1454正文、1591Sources、650Python+1Prolog，第15批27/50。六篇21公式对、12解释问答、六限范围来源、12SVG，58正式候选、18冻结payload、33候选文件精确合入。6580算法、68Vitest、198类型文件、三双语E2E和九张最终PNG实看通过。见[验收](../../docs/research/015-rl-scope-publication.md)。

当前publication-validation-015i对应最终出版。原型、稿件review/integrated、契约、checkpoint和stage只对应各自输入；24+8+8设置及草稿修订前原件全部保留，禁止重跑配置/拼稿/插图/出版一轮脚本或只刷新哈希。早期validator锚点替换错误、HTML间距、公式格式、中文比较符MDX失败及quiz间距修复均保留；无本组图形失败。

Options随机时长折扣不同于平均时长折扣；技能决策与真实环境步/建模成本分开。CMDP期望预算不保证逐轨迹安全，五次经验成本通过但真实超支保留。评测为合成数据，四独立训练单位与十评价回合分开，全部八区间保留；有限样本名义覆盖非保证。来源只核指定范围，单AI自查不是独立专家或全论文复现。

下一组agent-architectures/react-agents/tool-use/function-calling，按docs/batches/015.json；仍缺273题/546正文、200实质导读及配套深化/整版验收。单代理，复用4323，不增加用户标签；任一已知额度≤20%保存暂停，未知窗口不当零。保全基线a50df308076445243f4932e0c4df3001c8d6ad9b已核私有远端，CI为空。本出版准确SHA/CI另核；空CI不等于成功。

---

"""+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015i','--output','editorial/pending-015/preservation-015i-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015i.json',P/'preservation-015i-publication.json',P/'stage-validation-015i.json',P/'checkpoint-015i-integrated.json',P/'source-evidence-015i-partial.md',P/'manuscript-review-015i.md',P/'figure-review-015i.md',R/'docs/coverage.json',R/'tests/e2e/rl-scope.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
 write(output,dict(status='passed',date='2026-09-24',topics=3,articles=6,pairedEquations=21,exercisePairs=12,newSources=6,svgFiles=12,formalCandidateTests=58,algorithmRegressionTests=6580,vitestTests=68,typeCheckedFiles=198,indexedArticles=1454,htmlPages=1524,displayEquations=6428,bilingualE2EFlows=3,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidates and final publication; nine selected final-page captures directly viewed. Single AI author, not independent human or whole-edition acceptance. Private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Three bilingual topics accepted;727/1000 total;batch015 at27/50 in recorded scope.')
if __name__=='__main__':main()
