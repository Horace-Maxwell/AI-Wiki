"""Bind scoped 013d research and complete bilingual draft review once."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):
 with (P/name).open('x') as f:f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def main():
 settings=json.loads((P/'settings-013d.json').read_text());sources={s['id']:s for t in settings.values() for s in t['sources']}
 pages=sorted(Path('/private/tmp/aiwiki-finetuning-013d').glob('*-p*.png'));assert len(pages)==15
 write('source-visual-reading-013d.json',dict(reviewer='Single AI author',method='Actually viewed all15 selected method-page images; AppendixE NF4 values additionally read as extracted text. Not whole-paper review.',pages=[dict(path=str(p),sha256=sha(p)) for p in pages],sources=sources,existingSourceExtraScope={'ouyang-instructgpt-2022-v1':'Additional actual PDF6 visual reading:3.1 demonstration/RM/PPO distinction and3.2 user split/deduplication. Extracted text lines310–390 also read. Existing Source and access date unchanged.'}))
 write('source-evidence-013d.md','''# 013d 微调与参数高效适配：限定研究

2026-09-20，单AI作者，不是独立人工评审。八篇原论文缓存/文本SHA见pdf-downloads-013d.json；15选定方法页全部实际查看，页面SHA见source-visual-reading-013d.json。研究只支持下述范围，不声称读完全部论文或复现基准。

| 来源 | 实读位置与用于正文的事实 |
|---|---|
| FLAN v1 | 第2节开头文字、PDF3/4：62数据集/12任务簇、模板、簇留出、选项、30,000数据上限和3,000混合截顶及脚注公式 |
| T0 v1 | PDF4/5图2、任务类型留出与第4节统一输入/目标模板；分类是启发式，不等于技能无重叠 |
| InstructGPT v1 | PDF6：3.1三个训练阶段与3.2用户划分/去重；另读文字310–390，包括三种数据区别。旧Source精确保留，新位置只写审校locator |
| LoRA v2 | PDF4/5：4.1/4.2、BA、随机A/零B、alpha/r、权重合并、适配矩阵范围与多任务服务条件 |
| QLoRA v1 | PDF4/5第3节：NF4、双重量化、分页优化器、存储/计算类型；另读附录E文字的16个精确码本值 |
| Houlsby ICML2019 | PDF2/3第2/2.1节与图2：瓶颈、内外残差位置、近恒等初始化，另训LayerNorm和任务头 |
| Lester EMNLP2021 | PDF2/3第2/2.1节与2.2开头：输入软提示、冻结、参数数与初始化，跨度损坏目标的条件 |
| Li/Liang ACL2021 | PDF4/5第3.3与4.1–4.3、图2：条件似然、各层前缀、冻结时反传及重参数化 |

GitHub四作者项目固定提交和文件SHA见github-sources-013d.json。实际读取各README前26行、LICENSE前7行：microsoft/LoRA与artidoro/qlora为MIT；google-research/prompt-tuning与google-research/FLAN为Apache2.0。只校准实现入口、依赖和方法范围，不执行/复制上游代码，不把README性能自述当独立结论。QLoRA模型使用条件不由代码MIT许可替代。

六个原创NumPy程序：显式词特征的位任务、响应掩码二元表、SVD可核验的真实LoRA因子训练、NF4半字节打包及冻结量化基座训练、非线性残差适配器、冻结注意力中的软提示反传。NF4数值来自附录E，量化尺度使用明确标注的均匀整数教学代理，不冒充原FP8/DQ内核；未实现分页优化器。所有程序以float64运行，非GPU或真实语言模型基准。

42独立原型检查首次通过：全参数有限差分、精确频率/SVD参照、编码全值/奇数/零块、自动机以外的目标掩码、输入雅可比、冻结参数与提示梯度等。日志与stdout保留。契约创建时先修误写residual-networks被ID守卫拒绝，尚未写出settings/稿件；查目录后改为既有residual-connections，再成功创建，未修改目录或绕过守卫。
''')
 write('source-evidence-013d-drafts.md','''# 013d 十二篇完整双语稿检查

六题逐节单AI作者自查，非人工或独立同行评审；42显示公式对、24解释习题对、6完整原创程序。7个新来源加1精确复用，共8去重Source。66实际MDX检查首次通过；12生产schema、MDX/KaTeX、字面表达式、文案和6别名检查通过。

| 主题 | 独立性、专业条件与可核验教学点 | 双语/实现/习题检查 |
|---|---|---|
| instruction-tuning | 输入歧义、任务条件与模板/样本/任务家族泛化分开；FLAN混合截顶不是普遍建议 | 7公式；8样本无指令上限.75，模板同特征得1，陌生词与XOR各.75；梯度与4答案一致，不冒称语言理解 |
| supervised-finetuning | shifted target与mask按目标对齐；token与example平均改变有效分布 | 7公式；6监督目标含EOS，1/6对1/4与1/8，EOS极限.5/.6；prompt表行不动不推广为提示嵌入无梯度；4答案一致 |
| lora | 限制增量秩而非基座；随机A/零B、尺度、合并条件与SVD界的单位设计假设 | 7公式；.15625/.03125/数值零，双零停在.65625；rank2玩具参数不省；65,536/16,777,216与4答案对应 |
| qlora | NF4存储/BF16论文计算/float64教学分开；尺度代理非FP8，理论位数非峰值内存 | 7公式；36编码18字节+5尺度、4.5/4.126953125、量化误差与秩二损失参照；全部码本与因子梯度核验，4答案一致 |
| adapters | 一个tanh模块与Transformer内外残差分开；原论文另训LayerNorm/分类器 | 7公式；7参数玩具不省，99,136大模块；最佳仿射基线和.173170反例证明本例非仿射；全梯度/Jacobian及4答案对应 |
| prompt-tuning | 输入软提示与各层prefix分开；冻结权重仍保留输入导数，单层query固定是假设 | 7公式；6可训/33冻结、KL.00246440到.0000358258，soft标签损失非零；key/value双路径与4答案对应，位置和零提示边界明确 |

全部正文用具体输入、可检查反例和因果解释，无虚构经历或检测器保证。每题定义、假设、数字、实现限制、练习答案与引用对应；来源靠近实际论点。初次成功报告在整篇复核后输入未变，reviewed副本明确复用原报告，不声称新执行或只改哈希。六篇仍待计算图、正式候选和完整页面出版验收；当前生产613主题/1226正文不变。
''')
 r=json.loads((P/'draft-validation-013d-initial.json').read_text());assert r['status']=='passed' and r['tests']==66
 for name,digest in r['files'].items():assert sha(R/name)==digest
 reused=[]
 for a,b in [('draft-validation','json'),('draft-tests','txt'),('schema','json'),('schema','txt'),('prose','json'),('prose','txt'),('mdx','txt'),('literal','txt')]:
  old=P/f'{a}-013d-initial.{b}';new=P/f'{a}-013d-reviewed.{b}';assert not new.exists();shutil.copyfile(old,new);reused.append(dict(source=str(old.relative_to(R)),destination=str(new.relative_to(R)),sha256=sha(old)))
 write('draft-review-reuse-013d.json',dict(method='Unchanged successful initial checks reused after whole bilingual review; no rerun claimed.',files=reused))
 write('prototype-validation-013d.json',dict(status='passed',tests=42,initialFailures=0,environment='CPython3.12.4; NumPy1.26.4',scope='Six original prototypes; actual MDX separately66 checks.',files={str(p.relative_to(R)):sha(p) for p in sorted((P/'preflight-013d').glob('*')) if p.is_file()},logSHA256=sha(P/'prototype-tests-013d-initial.txt')))
 print('Six bilingual manuscripts and scoped source review recorded; no publication.')
if __name__=='__main__':main()
