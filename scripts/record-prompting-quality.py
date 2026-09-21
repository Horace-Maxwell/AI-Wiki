"""Record the reviewed mixed-kind manuscripts and scoped publication candidate evidence."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def main():
 settings=json.loads((P/'settings-013g.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scope=['任务条件化与参数变化、任务可辨识性分开。','提示业务合同、非AI基线、筛选偏差和独立评测。','有序示例、标签信息和输出词表，与ICL机制和答案投票分开。','接入、schema、算术、来源与重试，区别于约束解码。']
 engagement=['0→1重复不增证据，新输入1→3识别规则。','64同质量提示挑选能使八题验证期望分接近.89，测试仍.5。','穷举24排列；标签翻转使准确率为0，修正也有失败。','14发票候选经过四层剩11/6/5/2；价格编造仍能算术自洽。']
 for (t,d),ind,eng in zip(settings.items(),scope,engagement):
  r=reviews[t];method=json.loads((R/f'src/content/articles/en/{t}.mdx').read_text().split('---\n',2)[1])['reviewMethod']
  dims=dict(independence=ind,technical_precision=r['checks'][0]['zh'],understandability='从可预测的原创例子进入变量、假设、实现、边界及迁移；六锚点完整。',engagement=eng,reproducibility='28最终原型、44实际MDX、9图示与61修复后的正式候选检查通过；初始失败和精确修订全保留，正式测试直接执行候选MDX。',exercises='每题4解释答案，手算、机制、失败与迁移完整，见exercises及逐篇稿件记录。',bilingual=f"本题{d['formulas']}公式对、4答案对；全组24公式16答案逐节自查，程序与实际stdout对齐。",sources='六原论文与三规格对象；10方法页实看，HTML和GitHub限定文字范围见source-evidence-013g.md；2已有对象精确保留，不冒称整论文或原基准复现。')
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',method=method,qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files=r['files'])
 with (P/'quality-review-013g.json').open('x') as f:json.dump(dict(date='2026-09-20',scope='Four scoped AI technical checks; final page acceptance recorded separately.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 with (P/'source-evidence-013g-integrated.md').open('x') as f:f.write('''# 013g：四题图文与候选验收

八篇完整双语稿含24公式对、16解释答案对，4原创程序与9引用对象（7新+2精确复用）。44实际MDX、9图示与53联合检查通过。四题各四计算SVG，24响应式组合通过；八张选定最终独立图（每题中文390、英文1536）直接查看，数字与正文一致，所示文字无裁切。孤立图检查不是完整文章验收。

方差图首次9测试有1项失败：1.9999999999999998与理论2用了错误的精确等号。保留原测试，改成独立理论值1e-14相对/绝对容差，程序及资产完全不变。初始深度、精确小数和巨指数修订见preflight-revisions-013g与原型研究记录。

初始正式候选61测试有2错误：生成模块别名m与提示测试中的局部候选数m冲突。保留测试和生成工具原件后，单独使用article_module修复；程序/正文/资产不变。初次apply因缺少通过的阶段报告而拒绝，未写生产或冻结数据。一次过早发起的基线回归保存在publication-revisions-013g/premature-regression，不作最终出版证据。

新隔离目录的61正式检查与七项命令全部通过后，24冻结payload及42候选文件精确写入生产。两篇engineering、两篇concept，公式数量7/6/7/4按各自合同保留，不硬套模板。完整页面验收另记录；不得以这些检查代替整版完成或独立人工审校。
''')
 print('Four scoped quality records created; initial failures retained.')
if __name__=='__main__':main()
