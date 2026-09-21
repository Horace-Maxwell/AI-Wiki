"""Record verified013g progress while retaining all older handoff and QA history."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013g'
def main():
 assert '4 passed' in (E/'e2e.txt').read_text();assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==634
 p=R/'README.md';s=p.read_text();assert s.count('630 个主题的 1,260 篇')==1;p.write_text(s.replace('630 个主题的 1,260 篇','634 个主题的 1,268 篇'))
 summary='第13批上下文学习、提示工程、少样本提示与结构化输出正式新增四题八篇、24公式对、16解释习题、7新来源（另精确复用2项）和16计算SVG，本批34/50。61正式候选后冻结24payload；最终5005算法、60Vitest、165类型文件、1268索引、1338HTML/5324公式及4双语E2E通过，实看12最终页面图。见[出版验收](research/013-prompting-publication.md)。当前634主题/1268正文，仍缺366主题/732正文、200实质导读及配套深化；下一组模型可靠性与迁移六题待研究。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第13批思维链、自一致性');a=s[:i]
 for x,y in [('630','634'),('1,260','1,268'),('553','557'),('第13批30/50','第13批34/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 text='''# 013g四题已出版；续写可靠性、迁移与推理评测六题

累计634主题/1268正文、557Python+1Prolog、1461Sources，第13批34/50。见[出版验收](../../docs/research/013-prompting-publication.md)。四题八篇、24公式对、16答案对，7新来源另2精确复用；53图文联合/61最终正式候选，冻结24payload，42候选保留原件；出版英文随后按精确插空格清单修订。最终5005算法、60Vitest、165类型文件、4双语E2E通过，12最终页面图实看。

禁止重跑013g configure/write/assemble/refine/prepare/integrate/publish覆盖证据。两篇engineering、两篇concept，公式7/6/7/4，程序均demo()返回JSON。结构化例子有显式4096字节/深度16/小数位数与指数256边界；原Decimal精度、深度、巨指数修订全保留，正常stdout不变。图测试浮点等号修复和正式候选模块别名冲突全保留，未变正文/图；误提前启动的回归在publication-revisions-013g/premature-regression，不属于最终验收证据。

下一组按docs/batches/013.json：llm-hallucinations、llm-calibration、llm-distillation、model-merging、reasoning-evaluation、llm-limitations。尚未核读或写稿；先批量定位原论文与已有Source再写，避免与已出版的一般校准/蒸馏/评测重复。随后是本批检索十题。仍缺366主题/732正文、200实质论文导读和配套深化及整版验收。

英文排版纠错见editorial/corrections/013g-english-spacing。保护公式/程序/链接/科学计数法，167处仅插空格；冻结稿不变，最终检查重跑。

基线377b1866599dc71f0df890d1438c1e92fa8db4c4。预览4323/PID21614复用，首页及八篇共9路由200；静态Chrome验收独占4325，未新开标签。私有备份及CI须核准确SHA，空CI不等于成功。

---

'''
 p=P/'NEXT.md';p.write_text(text+p.read_text())
 p=R/'docs/QA.md';text='''# 2026-09-20：013g上下文与提示四题正式出版

四题八篇、24公式对、16答案对、4原创程序、16SVG与7新来源（另复用2项）。28最终原型、44实际MDX、9图示、53联合及61最终隔离候选检查通过，冻结24payload。5005算法、60Vitest、165类型文件与2KaTeX守卫、1268索引、1338HTML/5324公式及4双语E2E通过。实看12最终文章图、8独立图，24响应式图组合通过。

Decimal精度、深度和巨指数输入问题及原始失败均保留；图方差容差断言与正式测试局部别名冲突修复不改变正文数值或资产。过早启动的回归日志单独保存，不算最终通过。现有4323预览9路径200，剪贴板使用回调替身；未重复不变收藏/进度。检查为限定AI自查，非独立人工审校或整版完成。见[验收](research/013-prompting-publication.md)。私有远端及CI另按准确SHA核验。

---

''';p.write_text(text+p.read_text())
 print('Current counts updated; prior progress, QA and NEXT preserved.')
if __name__=='__main__':main()
