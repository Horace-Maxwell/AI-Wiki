"""Bind final 015e publication after actual checks and nine directly viewed captures."""
from pathlib import Path
import hashlib,importlib.util,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015e'
BASE='183543cf8ca398fb581c241fbee4cc9dc03a1d4c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(path,data):
 with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015e.json';assert not output.exists()
 checks=[('types','npm run check','Result (190 files)'),('algorithms',"AIWIKI_015E_SEED_REPORT=editorial/pending-015/publication-evidence-015e/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6407 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 719'),('build','npm run build','Indexed 1438 pages'),('links','.venv/bin/python scripts/check-links.py','6314 display equations verified across 1508 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/tree-planning.spec.ts','3 passed')]
 commands=[]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(719,1438)
 stage=json.loads((P/'stage-validation-015e.json').read_text());assert stage['status']=='passed' and stage['formalTests']==53 and len(stage['candidateFiles'])==33
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1574
 codes={c for f in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',f.read_text(),re.S)};assert len(codes)==642
 settings=json.loads((P/'settings-015e.json').read_text());captures=[];observations={}
 for topic in settings:
  selected=[]
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-015e-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dst=E/name
   assert src.is_file() and not dst.exists();shutil.copy2(src,dst);captures.append(str(dst.relative_to(R)))
   selected.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Directly viewed this exact final-page PNG; no identity inferred from SVG equality or a saved filename.'))
  observations[topic]=dict(screenshots=selected,observations='Localized identity, first reading viewport and full mobile figure readable; no overlap or clipping observed in selected captures. This does not inspect every paragraph or browser.')
 write(E/'observations.json',dict(reviewer='Single AI author',topics=observations,scope='Nine selected final-page captures actually viewed; other images not claimed as individually viewed.'))
 spec=importlib.util.spec_from_file_location('prep',R/'scripts/prepare-tree-planning-publication.py');prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 teaching={'mcts':'四颗石子引入搜索，分清下一次模拟与最后落子；模3独立解、随机与最优对手反例、预算不单调均可核。','alphazero':'搜索后留下可学习判断，用30/10计数、不同温度和CE梯度讲训练；有平局期望值不冒称赢率，程序的小型无平局范围明确。','muzero':'两步路线比较h/g/f；7.94手算连接奖励下标；覆盖和梯度正确仍有错序，失败原型与当前八种子区分。'}
 quality={}
 for t,row in settings.items():
  dims=dict(independence='三题分别覆盖无网络预算搜索、已知规则自博弈学习、潜动力学联合训练，翻译不增加主题计数。',technical_precision=prep.DETAILS[t][1],understandability=teaching[t],engagement=teaching[t],reproducibility='26实际MDX数学/边界/完整种子、18出版契约、9图形组成53正式候选，与全站6407重叠，不相加。候选训练与图形全种子证据对应。',exercises='每题四道理解、手算、反例或边界及迁移题，双语解释答案逐项核对。',bilingual=f'六章节论点、假设、{row["formulas"]}公式、程序、完整数字和四问答对应；公式/代码/引用自动一致，语义另逐节自查。',sources='UCT指定页、AlphaZero接受稿指定页、MuZero v2指定页及随文伪代码、固定OpenSpiel两个读域。不是六份独立实验，不声称Nature最终排版版、全源码审计或上游运行。',visual='本题中文手机、英文桌面与完整中文手机图三张最终PNG实看；此前六响应式场景和三张精确图实看。MCTS初次非负色标错误已保留修正。复制回调用替身；未重测所有共享存储或所有浏览器。')
  quality[t]=dict(status='checked',reviewer='Single AI author, not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files={l:sha(R/f'src/content/articles/{l}/{t}.mdx') for l in ('en','zh')})
 write(P/'quality-review-015e.json',dict(date='2026-09-23',scope='Three substantive AI self-checks and final pages; not whole-edition acceptance.',topics=quality))
 doc=R/'docs/research/015-tree-planning-publication.md';assert doc.is_file(),'Write substantive publication narrative before final binding'
 summary='第15批MCTS、AlphaZero与MuZero新增六篇、22公式对、12问答对、六来源和12SVG，本批19/50。53正式候选后冻结18payload；6407算法、68Vitest、190类型文件、1438索引、1508HTML/6314公式和三双语E2E通过，九张最终页面截图实看。见[出版验收](research/015-tree-planning-publication.md)。累计719题/1438正文，仍缺281题/562正文、200实质导读与配套深化；接续world-models。'
 path=R/'README.md';text=path.read_text()
 for before,after in [('716 个主题的 1,432 篇','719 个主题的 1,438 篇'),('716 bilingual topics (1,432 locale articles)','719 bilingual topics (1,438 locale articles)')]:assert text.count(before)==1;text=text.replace(before,after)
 path.write_text(text)
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批模型式强化学习与Dyna新增');head=old[:i]
 for before,after in [('716','719'),('1,432','1,438'),('639','642'),('第15批16/50','第15批19/50')]:head=head.replace(before,after)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-23：015e树搜索与学习三题出版，第15批19/50\n\n'+summary+'\n\n单AI自查；publication-validation-015e绑定最终记录，旧报告保留其时输入，不冒称整版完成。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text('''# 015e三题完成出版验收，接续世界模型

累计719题/1438正文、1574Sources、642Python+1Prolog，第15批19/50。新增MCTS、AlphaZero、MuZero六篇、22公式对、12问答对、六限范围Source与12SVG。53正式候选、33文件准确合入，冻结18payload；6407算法、68Vitest、190类型文件与三双语E2E通过，九张最终页面PNG实际查看。见[验收](../../docs/research/015-tree-planning-publication.md)。

当前权威publication-validation-015e；initial/drafts/integrated/stage记录各自输入，不可刷新SHA冒充重验。禁止重跑configure/assemble/refine/integrate/prepare/publish/finalize覆盖冻结稿。保留原型共享G失败、全部种子、负均值色标失败/修订和出版器漏传seed失败/修订；没有放宽容差或抹去次优结果。

MCTS保留128模拟错过必胜动作与非单调种子；AlphaZero259参数小型已知规则游戏不代表棋力；MuZero220参数八种子一个次优，真实环境不进搜索，MC目标/完整边归一/普通BPTT差异明确。原文与固定代码只核source-evidence-015e-partial记录范围，未声称Nature最终排版/上游执行/独立专家审校。

下一步world-models，再按第15批清单推进。仍缺281题/562正文、200实质导读与配套深化/整版验收；全目标active，默认单代理。复用4323，不加用户标签。任一已知额度窗口≤20%保存并暂停，另一窗口未知时不当作零。最近额度另核。

保全基线183543cf8ca398fb581c241fbee4cc9dc03a1d4c，准确私有远端已匹配、CI为空列表；本出版增量私有SHA与CI另核，空列表不是成功。

---

'''+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015e','--output','editorial/pending-015/preservation-015e-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015e.json',P/'preservation-015e-publication.json',P/'stage-validation-015e.json',P/'checkpoint-015e-integrated.json',P/'source-evidence-015e-partial.md',P/'manuscript-review-015e.md',P/'figure-review-015e.md',R/'docs/coverage.json',R/'tests/e2e/tree-planning.spec.ts'}
 files.update(E.iterdir());files.update(R/name for name in stage['candidateFiles'])
 for t in settings:files.update((R/'public/examples/generative'/t).iterdir())
 write(output,dict(status='passed',date='2026-09-23',topics=3,articles=6,pairedEquations=22,exercisePairs=12,newSources=6,svgFiles=12,formalCandidateTests=53,algorithmRegressionTests=6407,vitestTests=68,typeCheckedFiles=190,indexedArticles=1438,htmlPages=1508,displayEquations=6314,bilingualE2EFlows=3,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidates and final publication; nine selected final-page PNGs actually viewed. Single AI self-check, not independent expert or whole-edition acceptance; private backup/CI separate.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Three bilingual topics accepted;719/1000;batch015 at19/50 in recorded scope.')
if __name__=='__main__':main()
