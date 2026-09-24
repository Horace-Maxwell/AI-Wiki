"""One-shot final 015f acceptance after actual tests and three viewed page captures."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015';E=P/'publication-evidence-015f'
BASE='5b3f3b01825e52426b8bc610ff93581bfeed879f'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
 with p.open('x') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 output=P/'publication-validation-015f.json';assert not output.exists()
 commands=[]
 checks=[('types','npm run check','Result (192 files)'),('algorithms',"AIWIKI_015F_SEED_REPORT=editorial/pending-015/publication-evidence-015f/all-seeds.json .venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 6437 tests'),('vitest','npm test','68 passed'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 720'),('build','npm run build','Indexed 1440 pages'),('links','.venv/bin/python scripts/check-links.py','6330 display equations verified across 1510 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/world-models.spec.ts','1 passed')]
 for name,cmd,marker in checks:
  file=E/(name+'.txt');assert marker in file.read_text(),(name,marker)
  commands.append(dict(command=cmd,exitCode=0,log=str(file.relative_to(R)),sha256=sha(file)))
 assert 'pass 2' in (E/'types.txt').read_text() and (E/'algorithms.txt').read_text().rstrip().endswith('OK')
 coverage=json.loads((R/'docs/coverage.json').read_text());assert (coverage['actual']['bilingualTopics'],coverage['actual']['articles'])==(720,1440)
 stage=json.loads((P/'stage-validation-015f.json').read_text());assert stage['status']=='passed' and stage['formalTests']==30 and len(stage['candidateFiles'])==15
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 sources=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert sources==1577
 codes={c for f in (R/'src/content/articles/zh').glob('*.mdx') for c in re.findall(r'```python\n(.*?)\n```',f.read_text(),re.S)};assert len(codes)==643
 captures=[]
 for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
  name='aiwiki-015f-world-models-'+suffix+'.png';src=Path('/private/tmp')/name;dst=E/name
  assert src.is_file() and not dst.exists();shutil.copy2(src,dst)
  captures.append(dict(file=str(dst.relative_to(R)),sha256=sha(dst),method='Actually viewed this exact final-page PNG; not inferred from an SVG or filename.'))
 write(E/'observations.json',dict(reviewer='Single AI author',screenshots=captures,observations='Chinese mobile/English desktop reading identity and complete Chinese mobile computed figure readable, no observed overlap or clipping. Only selected screenshots directly viewed, not every paragraph or browser.'))
 dims=dict(independence='观察历史压缩与模型内训练控制器后的真实迁移，区别于有限表格规划或MuZero潜搜索。',technical_precision='推断与预测的参数信息、KL方向/beta1的ELBO条件、lambda有限bootstrap与真终止分别核；13控制程序加3独立概率推导。',understandability='相同位置相反速度引入历史充分性；两帧PCA、动力学/奖励拟合、CEM控制器逐步连接。',engagement='一维压缩的迁移差距及误差方向变号，不用好看重构替代真实评价；四解释问题含最小MSE.16与6.04/2.8区别。',reproducibility='16数学/控制/推导+6出版+8图共30正式检查，与6437回归重叠不相加；全部8种子和真实/模型独立预算保留，CLI只压缩展示。',exercises='四题理解、手算、反例与成本审计；中英答案逐项对应，数值独立核算。',bilingual='两篇六章、8公式、代码、八种子表、四问答及引用对应；自动一致性与逐节语义自查分开。',sources='2018会议PDF2—6、Dreamer预印本v3的2—6、固定作者TF2指定段；v3不指DreamerV3，代码不复制运行，未读全附录或复现基准。',visual='四SVG、六响应式场景、三精确图与三最终页面PNG实际看；公式局部滚动/全页无横溢出/搜索等通过，复制回调替身，不声称全部共享存储或浏览器重测。')
 write(P/'quality-review-015f.json',dict(date='2026-09-23',scope='One substantive AI self-check; not independent expert or whole-edition acceptance.',topics={'world-models':dict(status='checked',reviewer='Single AI author',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files={l:sha(R/f'src/content/articles/{l}/world-models.mdx') for l in ('en','zh')})}))
 doc=R/'docs/research/015-world-models-publication.md';assert doc.is_file()
 summary='第15批世界模型新增两篇、8公式对、4问答对、三来源与4SVG，本批20/50。30正式候选后冻结6payload；6437算法、68Vitest、192类型文件、1440索引、1510HTML/6330公式及一双语E2E通过，三张最终页面PNG实看。见[出版验收](research/015-world-models-publication.md)。累计720题/1440正文，仍缺280题/560正文、200实质导读与配套深化；接续离线强化学习与离策略评价。'
 path=R/'README.md';text=path.read_text()
 for a,b in [('719 个主题的 1,438 篇','720 个主题的 1,440 篇'),('719 bilingual topics (1,438 locale articles)','720 bilingual topics (1,440 locale articles)')]:assert text.count(a)==1;text=text.replace(a,b)
 path.write_text(text)
 path=R/'docs/PROGRESS.md';old=path.read_text();i=old.index('第15批MCTS、AlphaZero与MuZero新增');head=old[:i]
 for a,b in [('719','720'),('1,438','1,440'),('642','643'),('第15批19/50','第15批20/50')]:head=head.replace(a,b)
 path.write_text(head+summary+'\n\n'+old[i:])
 path=R/'docs/QA.md';path.write_text('## 2026-09-23：015f世界模型出版，第15批20/50\n\n'+summary+'\n\n单AI自查，publication-validation-015f对应最终输入；旧报告保留历史范围，不冒称整版完成。\n\n'+path.read_text())
 path=P/'NEXT.md';path.write_text('''# 015f世界模型出版验收完成，继续离线强化学习

累计720题/1440正文、1577Sources、643Python+1Prolog，第15批20/50。两篇8公式对/4解释习题对/三Source/4SVG；30正式候选、15文件精确合入，冻结6payload。6437算法、68Vitest、192类型文件、一次双语E2E及三张最终PNG实看通过。见[验收](../../docs/research/015-world-models-publication.md)。

当前publication-validation-015f，旧draft/integrated/stage各自输入不冒充新版本。PCA线性模型+CEM控制器并非VAE/RSSM/Dreamer复现；8种子全保留，一维误差可乐观/悲观，二维精确由任务可表达性决定。观察历史、KL/ELBO、有限lambda边界及真实/模型预算完整。原CLI/间距修订与旧记录保留，禁止重跑一轮脚本覆盖冻结稿。

下一组优先offline-rl与off-policy-evaluation，再imitation-learning/inverse-rl等；按docs/batches/015.json。仍缺280题/560正文、200实质导读及配套深化/整版验收。全目标active，默认单代理；复用4323，不加用户标签。任一已知额度剩≤20%保存暂停，另一窗口未知不能当零，当前余额另核。

保全基线5b3f3b01825e52426b8bc610ff93581bfeed879f已核私有远端匹配/PRIVATE，CI为空列表；本出版准确私有SHA与CI另核，空CI不是成功。

---

'''+path.read_text())
 subprocess.run([str(R/'.venv/bin/python'),'scripts/verify-publication-group.py','--baseline',BASE,'--pending','editorial/pending-015','--group','015f','--output','editorial/pending-015/preservation-015f-publication.json'],cwd=R,check=True)
 files={Path(__file__),doc,P/'quality-review-015f.json',P/'preservation-015f-publication.json',P/'stage-validation-015f.json',P/'checkpoint-015f-integrated.json',P/'source-evidence-015f-partial.md',P/'manuscript-review-015f.md',P/'figure-review-015f.md',R/'docs/coverage.json',R/'tests/e2e/world-models.spec.ts'}
 files.update(E.iterdir());files.update(R/n for n in stage['candidateFiles']);files.update((R/'public/examples/generative/world-models').iterdir())
 write(output,dict(status='passed',date='2026-09-23',topics=1,articles=2,pairedEquations=8,exercisePairs=4,newSources=3,svgFiles=4,formalCandidateTests=30,algorithmRegressionTests=6437,vitestTests=68,typeCheckedFiles=192,indexedArticles=1440,htmlPages=1510,displayEquations=6330,bilingualE2EFlows=1,viewedPageScreenshots=captures,commands=commands,scope='Exact frozen candidate and final publication; three final-page PNGs actually viewed. Single AI author, not independent expert or whole-edition acceptance. Private backup/CI separate.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)}))
 print('World models accepted;720/1000;batch015 at20/50 in recorded scope.')
if __name__=='__main__':main()
