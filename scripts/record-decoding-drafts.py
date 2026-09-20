"""Record actual scoped 013c reading/review; reuse unchanged successful checks."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):
 with (P/name).open('x') as f:f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def main():
 settings=json.loads((P/'settings-013c.json').read_text())
 sources={s['id']:s for t in settings.values() for s in t['sources']}
 images=sorted(Path('/private/tmp/aiwiki-decoding-013c').glob('*-p*.png'));assert len(images)==13
 write('source-visual-reading-013c.json',dict(reviewer='Single AI author',method='All thirteen rendered paper pages actually viewed earlier in this continuing turn; scope recorded per Source, not whole-paper reading.',pages=[dict(path=str(p),sha256=sha(p)) for p in images],sources=sources))
 write('source-evidence-013c.md','''# 013c 解码：来源、范围与原创实现

2026-09-20，单AI作者检查，不是独立人工评审。六篇原论文的方法页已实际查看，共13页；下载及文本哈希见pdf-downloads-013c.json，图像哈希与逐来源范围见source-visual-reading-013c.json。原论文及页面图不复制进仓库。

| 来源 | 实读范围与借鉴 | 未覆盖 |
|---|---|---|
| Leviathan等，ICML2023 | 2.2文字，PDF3/4的2.3、算法1、接受质量、iid块长期望与成本假设；目标p/草稿q | T5和GPU速度复现 |
| Chen等，v1 | PDF3/4算法2、条件评分、修正拒绝与硬件条件；该文目标q/草稿p与本站相反 | Chinchilla基准 |
| Holtzman等，v2/ICLR2020 | PDF4–6：3.1核定义/归一化，3.2 top-k、3.3温度及4.1设置 | 通用最优参数、跨任务质量保证 |
| Fan等，ACL2018 | PDF5/6：5.4 top-10、温度与150词故事设置 | 训练/翻译/故事基准复现 |
| Hokamp与Liu，ACL2017 | PDF3/4图3、算法1、时间/覆盖轴、open/closed与短语延续；补读3.1/3.2覆盖、连续性及子词文字 | 完整GBS翻译系统 |
| Post与Vilar，NAACL2018 | PDF3/4的3–3.3、图2、固定总束宽、覆盖组、候选、短语回退和重分配 | 完整DBA或普适常数复杂度结论 |

GitHub三个截点前固定提交见github-sources-013c.json。实读各README前32行和LICENSE前5行：ari-holtzman/degen为作者项目，GPL3；chrishokamp/constrained_decoding为作者参考实现，MIT；romsto/Speculative-Decoding是社区实现，MIT，不能冒称作者官方实现。只用来校准实现入口与教学缺口；未运行、翻译或复制上游代码。六个Source为新对象；共享来源在四题间复用。

四个原创NumPy程序分别执行真正分块拒绝采样、稳定温度变换、截断规则和短语有限状态搜索。28独立原型检查通过，包括全部27种三词元输出的分支精确概率、有限差分导数、极端数值、最短核、操作顺序、穷举合法质量与条件概率连乘。stdout与程序留在preflight-013c。

首次28检查有3项失败：NaN草稿成本未拒绝、异号极端logit相减溢出、原0.75阈值未构成顺序反例。原程序/失败日志保留于preflight-revisions-013c/initial-boundaries及prototype-tests-013c-initial.txt。分别增加有限性校验、仅对溢出条目先除后减、将例子阈值改成0.6；未弱化断言。修后28检查见reviewed日志。原型检查不替代完整MDX与出版验证。
''')
 write('source-evidence-013c-drafts.md','''# 013c 八篇完整稿复核

单AI作者逐节比对四题全部中英文body；正文程序随后由44实际MDX检查执行，非独立人工审校。共28显示公式对、16带解释答案练习对、六去重来源。八稿生产schema、MDX/KaTeX、字面表达式、文案检查及四别名全部通过。

| 主题 | 专业、独立性与边界 | 可理解、反例与练习 | 双语与计算证据 |
|---|---|---|---|
| speculative-decoding | 分布保持、前缀条件与成本假设分开；不冒充GPU服务 | 接受质量加残差的手算；错误重采产生.35/.39/.26；四答案 | 8公式；两论文符号相反已说明；27输出精确穷举、4000样本、2.112迭代、iid假想曲线与真实Markov区分 |
| sampling-temperature | 固定有限logit/支持集；校准与生成目标分开 | 错误最高分、并列零温极限、熵与准确率区分；四答案 | 7公式；36/46等概率、熵、导数与有限差分；极端logit先减溢出修正、导数仅中等值 |
| top-k-top-p | 精确大小和平局阈值不同；单步TV不扩张为序列保证 | 平/尖分布、跨阈值、.6顺序反例；四答案 | 6公式；12/17、5/17、TV.15及25/34、9/34对应；端点1与正支持说明完整 |
| decoding-constraints | 合法/最优/条件采样三目标；明确非完整GBS/DBA | AB连续性、XAB对ABX、局部掩码对未来质量；四答案 | 7公式；6合法输出总.37，.224/.072、三种起始质量；按状态束总预算更大、不作普适最优声称 |

文案使用具体输入和因果解释，不编造个人经历、检测器保证或专家评审。论点、假设、公式、数字、练习答案、引用范围逐节对应；无正文修订。初次实际检查成功后复用结果为reviewed，复用映射逐文件绑定原报告与输入SHA，未声称重复执行。仍待计算图、正式候选、冻结及整站/整页验收；生产609/1218不变。
''')
 r=json.loads((P/'draft-validation-013c-initial.json').read_text());assert r['status']=='passed' and r['tests']==44
 for name,digest in r['files'].items():assert sha(R/name)==digest
 reused=[]
 for a,b in [('draft-validation','json'),('draft-tests','txt'),('schema','json'),('schema','txt'),('prose','json'),('prose','txt'),('mdx','txt'),('literal','txt')]:
  old=P/f'{a}-013c-initial.{b}';new=P/f'{a}-013c-reviewed.{b}';assert not new.exists();shutil.copyfile(old,new)
  reused.append(dict(source=str(old.relative_to(R)),destination=str(new.relative_to(R)),sha256=sha(old)))
 write('draft-review-reuse-013c.json',dict(method='Actual initial checks reused after whole bilingual prose review; no input changed and no rerun claimed.',files=reused))
 write('prototype-validation-013c.json',dict(status='passed',tests=28,initialFailures=3,environment='CPython3.12.4; NumPy1.26.4',scope='Original prototypes only; actual MDX checks recorded separately.',files={str(p.relative_to(R)):sha(p) for p in sorted((P/'preflight-013c').glob('*')) if p.is_file()},logSHA256=sha(P/'prototype-tests-013c-reviewed.txt')))
 print('Scoped sources and unchanged reviewed checks recorded; no publication.')
if __name__=='__main__':main()
