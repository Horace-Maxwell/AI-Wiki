"""Record the completed scoped six-topic review, retaining failures and exact file bindings."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(p,s):
 with p.open('x') as f:f.write(s)
def main():
 topics=json.loads((P/'settings-013f.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 unique=['条件轨迹概率、答案边缘与步骤有效性分开，区别于一般下一词元预测。','聚合多个已生成答案，区别于单路径提示与树搜索。','把状态、提议、评分及控制分开，区别于事后票选。','在总预算与成本下选择并行、修订及题间分配，区别于只谈样本数。','训练或使用步骤评价，区别于最终结果评价及未来价值。','任务判定器与奖励目标，区别于偏好评分和步骤标签。']
 examples=['9到18与8到18对照，正确质量.375不同于步骤有效质量.33。','共同冲击rho.4导致极限.76，错误众数在51票时更差。','算24，窄束错过6/(1-3/4)，先预测再运行。','分配(2,3,6,1)，扣探测预算后参照结果下降；修订也会破坏正确答案。','错步骤碰巧得10，ORM给同分而PRM下降；先错后遮罩可检查。','24和6*4投机通过数值验证，精确用牌要求拒绝；策略分布随之变化。']
 for (t,d),ind,eng in zip(topics.items(),unique,examples):
  r=reviews[t]
  ev={'independence':ind,'technical_precision':r['checks'][0]['zh'],'understandability':'从原创算术或有限概率例子进入定义；intuition/theory/implementation/limitations/exercises/research六锚点；条件、单位与简化明示。','engagement':eng,'reproducibility':'42原型最终通过，66实际MDX、11计算图、77图文联合与89正式候选检查通过；初始NaN输入失败另保留，不声称首次全绿。','exercises':'每题四组解释答案，覆盖手算、机制、反例和迁移条件，见exercises锚点及逐题草稿检查。','bilingual':'六题十二稿逐节AI自查；42公式对、24答案对，正文程序完全一致，实际stdout核对。','sources':'六固定原论文限定方法核读，14选定方法页实看，额外文本范围和三作者仓库片段见source-evidence-013f.md；未复现原基准。'}
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',method=r['reviewMethod'] if 'reviewMethod' in r else json.loads((R/f'src/content/articles/en/{t}.mdx').read_text().split('---\n',2)[1])['reviewMethod'],qualityDimensions={k:dict(status='checked',evidence=v) for k,v in ev.items()},files=r['files'])
 write(P/'quality-review-013f.json',json.dumps(dict(date='2026-09-20',scope='Six scoped AI technical checks; final page acceptance recorded separately. Not independent human review.',topics=rows),ensure_ascii=False,indent=2)+'\n')
 text='''# 013f：六题图文与正式候选检查

2026-09-20。十二篇完整稿的42公式对、24解释答案对、六原创程序与六原论文引用逐题对应。42原型、66实际MDX、11图示检查以及77图文联合检查通过。七项隔离验证含89正式候选检查通过后，36不可变payload与60候选文件精确写入生产；未在冻结后修改正文。详见checkpoint-013f-integrated.json、stage-validation-013f.json及逐篇quality-review-013f.json。

六题24SVG均由实际正文程序结果生成。36响应式组合无几何错误，六题的中文390与英文1536共12张最终独立图直接查看：概率质量、相关投票、搜索计数、预算、两类标签及严格验证器均与正文计算一致。中文手机和英文宽图未见裁字或数字遮挡；此处不是全篇像素验收。相关证据在figure-evidence-013f。

两次改动均保留原始输入：过程模型初始42项原型检查中，NaN正则边界未拒绝导致1项失败；补有限值检查后42项通过，正常输出逐字节不变。图示英文标签间距在浏览器验收前修正，figure-revisions-013f/english-spacing保留原渲染器和全部30资产；六data.json完全不变。没有伪报初始失败为成功或虚构浏览器重跑。

研究范围仅为source-evidence-013f.md记录的方法页/文字及固定GitHub README/许可片段。所有计算均为原创有限模型；没有AI推理调用、真人标注、GPU训练、PPO/GRPO实现或原基准复现。完整页面、检索、构建和私有备份另记录，联合检查不等于整版完成。
'''
 write(P/'source-evidence-013f-integrated.md',text)
 print('Six scoped reviews bound to final files; prior failures retained.')
if __name__=='__main__':main()
