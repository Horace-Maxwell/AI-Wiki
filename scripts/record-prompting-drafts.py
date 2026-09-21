"""Bind actual013g scoped research, original numerical checks and full bilingual drafts."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';C=Path('/private/tmp/aiwiki-prompting-013g')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,s):
 with p.open('x') as f:f.write(s)
def main():
 assert 'Ran 28 tests' in (P/'prototype-tests-013g-decimal-range.txt').read_text() and (P/'prototype-tests-013g-decimal-range.txt').read_text().rstrip().endswith('OK')
 dr=json.loads((P/'draft-validation-013g-reviewed.json').read_text());assert dr['status']=='passed' and dr['tests']==44
 for name,h in dr['files'].items():assert sha(R/name)==h
 research='''# 013g：上下文、提示与结构化输出的限定研究

2026-09-20，事实截点2026-09-04。单AI作者核读与原创教学计算，不是独立人工同行审查。

| 来源 | 真正读到的范围及使用限制 |
|---|---|
| Garg等2208.01066v1 | 实看PDF3/4第2—3节并读对应文本：函数任务采样、前缀损失、从零数值Transformer、最小二乘基线。本文有限贝叶斯程序不是Transformer或其机制的证明 |
| Reynolds/McDonell2102.07350v1 | 实看PDF2/3第3.1/3.2节及表1说明：有限法译英实验、格式与示例影响。作者明确API条件/模型大小关系不确定，未复现64-shot；不泛化为零样本总胜或角色句式普适 |
| Min等2202.12837v1 | 实看PDF3/4，读第3—4节对应文本：26任务，默认16示例，较大模型仅六数据集子集；正确/随机标签及正确比例/数量消融。不是正确标签一概无用 |
| Zhao等2102.09690v1 | 实看PDF5第5节与脚注：无内容输入、对角缩放概率、softmax与argmax；脚注4区别于置信度校准。脚注7印有W为零的生成方案，未照搬为算法；教学程序只按正文分类排名思路，明确比值归一概率不同于softmax |
| Geng等2501.10868v1 | PDF3—6方法文字、实看PDF7第5节：表1总9558schema；共同覆盖实例上的效率、声明/经验/真实覆盖，单次贪心和format启用条件。首版标题与当前仓库宣传分开，不引用为最新引擎排名 |
| Brown等2005.14165v4 | 实看PDF6/7第2节与图2.1；另读PDF3图1.1说明。上下文前向与微调区分；保留已有brown-gpt3-2020-v4 Source对象，本次阅读另列，不冒充全论文复现 |
| JSON Schema Validation2020-12 | HTML文字第6.1.1/6.1.2、6.2.2/6.2.4、6.3.2、6.5.3、7.2.1/7.2.2：整数数值、枚举、边界、长度、必需与format词汇表。规格文字发布于2022-06-16，2020-12是方言名 |
| JSON Schema Core2020-12 | HTML文字第10.3.2.3 additionalProperties：同schema属性关联，省略相当空schema。手写发票合同不冒充完整schema引擎 |
| RFC8259 | HTML文字第4—6节相关段落：重复名SHOULD唯一、不同实现行为、数组及数字开头。接入拒绝重复是本应用更严策略，不是声称文法绝对禁止；已有rfc8259-json Source精确保留 |

共10张方法页直接查看。缓存原文与页图留临时目录，不上传论文或页面截图；下载报告和原始链接可重取。早期批量文本输出有截断，未将被截断段落冒称读过；关键Min/Zhao/Geng定义随后通过上述页面实际查看确认。

三个作者仓库均只读固定README前25行，dtsip项目另读LICENSE前9行（MIT）。版本见github-sources-013g.json；另两项目根目录没有许可文件，不据此复制代码或数据，不推断全仓库一定无许可。未执行上游指令、安装其依赖或使用模型权重。README只用于辨认项目及教学组织，不替代论文结论。

四原创程序分别枚举15任务后验、算精确二项最大值并模拟筛选、穷举24示例顺序、验证14发票候选。全部本地无API/LLM/GPU：前两小模型不冒充神经网络；核分类器近因效应是设定；结构验证只支持单一合同。Python3.12.4、NumPy1.26.4；结构化输出程序只用标准库。

保留三次明确修订：首次单测前发现Decimal默认精度问题，改有界解析+Fraction；初始28测试有1项深层嵌套拒绝失败，加显式容器深度16并新增16/17边界；组稿后的额外巨指数探测实际触发InvalidOperation，改为正常拒绝路径并补测试，只更新对应中英文程序块。初稿、失败证据、最终28原型与44实际MDX记录都保留；正常stdout逐字节未变。
'''
 write(P/'source-evidence-013g.md',research)
 draft='''# 013g：四题八篇完整双语稿的实际检查

2026-09-20。单AI作者逐节技术与翻译自查，非独立人工审校。4独立主题、8完整稿、24显示公式对、16解释答案对、4完整原创程序、9去重引用候选（7新+2精确复用）。44检查实际执行MDX程序，8篇schema/文案/MDX-KaTeX/字面表达式及4份别名检查通过。初始与修订日志分别保留，reviewed为修复后真实重跑。

| 主题 | 独立性、专业性、可理解性与有趣的核对 |
|---|---|
| in-context-learning | 任务条件化不同于权重更新；15仿射规则，0→1留五斜率，查询2均值1方差8；重复无噪声例无新增辨识，1→3确定预测5。贝叶斯解释不冒充Transformer机制；Gaussian假设和风险分解、复杂度均明示。7公式/4答案双语对应 |
| prompt-engineering | 工程模板包括业务合同、非AI基线、开发/选择/测试、覆盖和成本。64同质量候选八题验证的期望最高分.89003987775，独立测试仍.5；不能当实测提示结果。JSON串行化不是注入防线；无有效输出时条件准确率None。6公式/4答案对应 |
| few-shot-prompting | 示例选择区别于ICL机制与生成后投票。24顺序全部枚举，gamma.5原始范围.5到1；gamma.2校正仍最低.75；翻转标签得0。比值归一与论文softmax概率不同但排名同。Min任务/模型范围限定，7公式/4答案对应 |
| structured-output | 工程模板分接入/schema/算术/来源与预算失败；非AI结构化基线。14候选剩11/6/5/2，链式条件率无需独立。3.0为整数值、true非数，重复键为更严策略，精确小数与有界解析有实际对抗测试。4公式/4答案对应 |

每篇从可运行或可手算例子进入定义，六锚点完整；四题所有论点、条件、示例数字、程序、习题与引用逐语言比对。公式相同及代码相同有44实际检查；语义对应是单作者自查，不由schema工具推断。工程两题kind=engineering，其他两题concept，均intermediate；后续正式候选工具必须按settings使用各自kind和公式数量，不能硬编码concept或7公式。

仍待16计算SVG、正式候选、冻结、整站构建和四条完整双语页面验收。本组不增加生产630主题/1260正文。来源及原型审查详见source-evidence-013g.md；不要重跑configure/write/assemble/refine覆盖保留稿。
'''
 write(P/'source-evidence-013g-drafts.md',draft)
 pages={n:ps for n,ps in [('icl-garg-v1',[3,4]),('prompt-reynolds-v1',[2,3]),('demonstrations-min-v1',[3,4]),('calibrate-zhao-v1',[5]),('structured-geng-v1',[7]),('gpt3-brown-v4',[6,7])]}
 viewed=[dict(source=n,pdfPage=i,path=str(C/'pages'/f'{n}-{i}.png'),sha256=sha(C/'pages'/f'{n}-{i}.png')) for n,ps in pages.items() for i in ps]
 files=[p for p in (P/'preflight-013g').glob('*') if p.is_file()]+[p for p in (P/'preflight-revisions-013g').rglob('*') if p.is_file()]+[P/'settings-013g.json',P/'source-evidence-013g.md',P/'source-evidence-013g-drafts.md',P/'prototype-tests-013g-initial.txt',P/'prototype-tests-013g-reviewed.txt',P/'prototype-tests-013g-decimal-range.txt',Path(__file__),R/'scripts/configure-prompting-drafts.py',R/'scripts/write-prompting-bodies.py',R/'scripts/refine-prompting-decimal-ingestion.py']
 result=dict(status='passed',date='2026-09-20',method='Single AI author; scoped source reading and28 independent original-program tests. Actual drafted MDX has44 separate tests. No human peer review, model API or original-paper benchmark reproduction.',viewedPDFPages=viewed,tests=28,files={str(p.relative_to(R)):sha(p) for p in files})
 write(P/'prototype-validation-013g.json',json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print('Actual scoped research and eight bilingual drafts recorded; no publication.')
if __name__=='__main__':main()
