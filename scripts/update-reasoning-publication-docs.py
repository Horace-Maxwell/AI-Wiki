"""Publish the verified 013f handoff without replacing historical entries."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013f'
def main():
 assert '6 passed' in (E/'e2e.txt').read_text()
 assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==630
 summary='第13批思维链、自一致性、思维树、推理时计算、过程监督与可验证奖励正式新增六题十二篇、42公式对、24解释习题、6新来源与24计算SVG，本批30/50。89正式候选后冻结36payload；最终4944算法、60Vitest、163类型文件、1260索引、1330HTML/5276公式及6双语E2E通过，实看18最终页面图。见[出版验收](research/013-reasoning-publication.md)。当前630主题/1260正文，仍缺370主题/740正文、200实质论文导读及配套深化；下一组上下文学习与提示四题完成资料缓存，尚待方法核读。'
 p=R/'README.md';s=p.read_text();assert s.count('624 个主题的 1,248 篇')==1;p.write_text(s.replace('624 个主题的 1,248 篇','630 个主题的 1,260 篇'))
 p=R/'docs/PROGRESS.md';s=p.read_text();marker='第13批RLHF、奖励模型、DPO';i=s.index(marker);a=s[:i]
 for x,y in [('624','630'),('1,248','1,260'),('547','553'),('第13批24/50','第13批30/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 nexttext='''# 013f六题已出版；续写013g上下文与提示四题

累计630主题/1260正文、553Python+1Prolog、1454Sources，第13批30/50。见[出版验收](../../docs/research/013-reasoning-publication.md)。89正式候选后冻结36payload；最终4944算法、163类型文件、6完整双语E2E通过，18最终页面图实看。初始NaN边界失败和英文图标签间距改动完整保留；无冻结后改稿。禁止重跑013f configure/assemble/record/integrate/prepare/publish/refine覆盖证据。

下一组in-context-learning、prompt-engineering、few-shot-prompting、structured-output见[intake-013g.md](intake-013g.md)。六固定PDF、三规范网页和三作者仓库README已缓存，仅发现及下载，尚未方法核读。已有GPT3 v4与RFC8259 Source保留，补实际locator而不重复登记。两项目根目录未检出许可不能当复制授权。

本组42公式对、24解释习题、6新来源和24计算SVG，77图文联合检查。绘图链reasoning→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp，程序均demo()返回JSON。阶段60候选文件与出版完全一致；六题分别说明合成分布、相关投票、精确搜索、成本、步骤标签及严格验证器，不冒充实际LLM训练/推理。

基线4a129048514815070614f259ab5204bcc8971e15。预览4323/PID21614复用，目录与十二新文章共13路由200，未新增标签；静态E2E独占4325。私有备份和CI另核准确SHA，空CI不是成功。仍缺370主题/740正文、200实质导读及配套深化与整版验收。

---

'''
 p=P/'NEXT.md';p.write_text(nexttext+p.read_text())
 p=R/'docs/QA.md';q='''# 2026-09-20：013f推理六题正式出版

新增六题十二篇、42公式对、24答案对、六新来源、六原创程序、24SVG。42最终原型、66实际MDX、11图示、77联合与89隔离候选检查通过，36冻结payload和60候选文件精确保全。4,944算法、60Vitest、163类型文件及2KaTeX守卫、1,260索引、1,330HTML/5,276公式和6双语E2E通过。实看18最终页面截图和12最终孤立图，36响应式图组合通过；限定AI自查非独立人工审校。

原型NaN正则边界失败与修复、图英文标签间距修订原件均保留，数值结果不变。现有4323预览13路径200，静态Chrome验收独占4325；剪贴板回调替身，未重复不变的收藏/进度。下一组四题仅资料缓存，不提前计数。详见[验收](research/013-reasoning-publication.md)及对应绑定证据。私有远端与CI另按准确提交核查。

---

''';p.write_text(q+p.read_text())
 print('README/current progress updated; QA and NEXT history preserved.')
if __name__=='__main__':main()
