"""Record verified 013h counts and preserve all earlier handoff/QA history."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def main():
 assert '6 passed' in (P/'publication-evidence-013h/e2e.txt').read_text();assert json.loads((R/'docs/coverage.json').read_text())['actual']['bilingualTopics']==640
 p=R/'README.md';s=p.read_text();assert s.count('634 个主题的 1,268 篇')==1;p.write_text(s.replace('634 个主题的 1,268 篇','640 个主题的 1,280 篇'))
 summary='第13批幻觉、校准、蒸馏、模型合并、推理评测及能力局限新增六题十二篇、29公式对、24解释习题、11新来源（另复用2项）及24计算SVG，本批40/50。89正式候选后冻结36payload；5094算法、60Vitest、166类型文件、1280索引、1350HTML/5382公式和6双语E2E通过，18最终页面图实看。见[出版验收](research/013-reliability-publication.md)。当前640主题/1280正文，仍缺360主题/720正文、200实质导读及配套深化；下一组十个检索主题已缓存资料，尚未方法核读或写稿。'
 p=R/'docs/PROGRESS.md';s=p.read_text();i=s.index('第13批上下文学习、提示工程');a=s[:i]
 for x,y in [('634','640'),('1,268','1,280'),('557','563'),('第13批34/50','第13批40/50')]:a=a.replace(x,y)
 p.write_text(a+summary+'\n\n'+s[i:])
 text='''# 013h六题已出版；续写检索十题

累计640主题/1280正文、563Python+1Prolog、1472Sources，第13批40/50。见[验收](../../docs/research/013-reliability-publication.md)。本组六题十二篇、29公式对、24解释答案，11新来源另2精确复用；42原型/66实际MDX/11图/77联合/89正式候选通过，冻结36payload，60候选与生产完全一致。最终5094算法、60Vitest、166类型文件、6双语E2E通过，18最终页面图实看，无冻结后正文变动。

禁止重跑013h configure/assemble/refine/integrate/prepare/publish覆盖已冻结与验收证据。原型首次测试前修正了概率闭端点指标及答案变化算术；测验干扰项在冻结前具体化；手机图标题越界修复、E2E生成词Tokenizer大小写修复全保留。初始typecheck.txt只有165文件，最终types.txt含新E2E的166文件；其余报告适用范围见source-evidence-013h-integrated.md。

六题程序均demo()返回JSON。两篇concept为蒸馏/合并，四篇engineering，其公式分别按settings-013h保存，不统一硬编码。正式测试统一article_module绑定。图复用reliability→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp链。

下一组见[intake-013i.md](intake-013i.md)：information-retrieval、inverted-index、boolean-retrieval、bm25、vector-space-retrieval，随后dense-retrieval、sparse-neural-retrieval、hybrid-search、cross-encoder-reranking、bi-encoders。八PDF/四公开仓库按清单缓存成功，目前仅发现/下载，未核读或写稿。复用原ir-book与TF-IDF Source时保留原对象，新阅读写locator。一般knowledge-distillation、uncertainty-calibration、calibration-metrics尚待后续批次，不能称已出版；本组六题的导航均指已出版或同组主题。

本轮基线30fe9a87ce564725cae1cab7386c2f7cbfc8bd64。预览4323/PID21614复用，静态E2E独占4325，无新增用户标签。备份准确SHA及PRIVATE可见性须在提交后核，CI空列表不等于成功。仍缺360主题/720正文、200实质导读、配套深化及整版验收。

---

'''
 p=P/'NEXT.md';p.write_text(text+p.read_text())
 p=R/'docs/QA.md';p.write_text('''# 2026-09-20：013h模型可靠性与迁移六题

六题十二篇、29公式对、24答案对、六原创程序、24SVG及11新来源（另精确复用2项）。42原型、66实际MDX、11图、77联合及89正式候选通过后冻结36payload，60候选字节与最终生产一致。5094算法、60Vitest、166类型文件与2KaTeX守卫、1280索引、1350HTML/5382公式及6双语E2E通过；18最终页面图与12独立图实看，36图响应式组合通过。

校准端点和算术变体在初次测试前修正，测验干扰项在冻结前具体化；手机图标题裁切及E2E生成器大小写拒绝保留原因与原件。无冻结后改稿，无LLM训练或基准复现。旧内容与来源/审校/关系保全；限定单AI作者检查，非独立人工审校或整版完成。见[验收](research/013-reliability-publication.md)。静态Chrome4325；预览4323复用，剪贴板使用回调替身，不重复不变收藏/进度。准确私有远端SHA及CI另核。

---

'''+p.read_text())
 print('Verified current counts updated; prior QA/NEXT/history retained.')
if __name__=='__main__':main()
