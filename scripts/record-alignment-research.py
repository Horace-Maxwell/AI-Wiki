"""Record actual 013e scoped reading and original numerical preflight; no publication."""
from pathlib import Path
import hashlib,json,platform
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';CACHE=Path('/private/tmp/aiwiki-alignment-013e')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 pages=sorted(CACHE.glob('*-p*.png'));assert len(pages)==11
 text='''# 013e 对齐五题：限定研究与原创程序

2026-09-20，单AI作者技术核读，不是独立人工评审。生产仍619主题/1238正文；这里的研究和程序不计新主题。013d已备份fe641815f4b636b631daaeb337c8f6564fb91a0a，PRIVATE、远端分支精确一致；该SHA的CI查询为空，不是CI通过。

六份固定PDF与三个GitHub仓库的地址、版本和SHA分别见pdf-downloads-013e.json、github-sources-013e.json。11张选定方法页全部实际查看；抽取文本另读下列节，不声称阅读全文。

| 原论文 | 已读位置、借鉴点与边界 |
|---|---|
| Christiano et al. 2017 v1 | 第2.2节及2.2.1—2.2.4开头；PDF5实看。轨迹/比较/奖励拟合异步循环，A2C用于Atari、TRPO用于模拟控制；片段回报求和的选择概率，软平局标签、不可比丢弃，负交叉熵、集成与10%随机回应混合。教学模型只用未混合的基础选择模型，不冒充完整配方 |
| Rafailov et al. 2023 v2 | 第3—4节，PDF3/4实看，另读第4节梯度与流程文字。BT、奖励负对数似然、KL正则目标、参考策略乘指数奖励、配分函数抵消与DPO。v2日期2023-12-13；不是最新v3。等价推导须有正支持、可表示策略、恰当偏好假设；有限数据不保证全局目标恢复 |
| Stiennon et al. 2020 v1 | 第3.1及3.4文字，PDF5/6实看。TL;DR比较、奖励、PPO流程；RM标量头与参考策略KL惩罚。PDF5所印loss为正log-sigmoid，确实未显示负号，不是OCR漏字。正文使用明确最小化的负对数似然，与Christiano和DPO一致，不照搬符号错误；不推测作者意图、不抹改原资料 |
| Bai et al. 2022 v1 | 第3.1/3.2及4.1/4.2开头文字；PDF7/10/11实看。原则指导批评/修订再监督微调；无害性AI偏好与有用性人类标签混合；独立反馈模型的选项概率归一化，原工作CoT标签裁到40—60%是其经验设置。不能称完全无人类输入或规则自动保证安全 |
| Lee et al. 2023 v2 | 第2.1.1、2.1.2、2.2、2.3开头与4.3/4.4文字；PDF3/4实看。两种候选顺序后先对齐身份再平均概率；蒸馏RM与直接评分两条路径；1—10分概率加权后映射[-1,1]。AI标签一致率、人类胜率与无害率是不同指标。v2日期2023-12-01，标题为Scaling RLHF with AI Feedback；不能混用后续v3标题。原性能表只读到文字，本文不复现其数值 |
| Gao et al. 2022 v1 | 第2.1/2.2及其前BoN文字，PDF4实看。实验的gold是6B奖励模型，非客观人类真实效用；合成确定偏好、代理模型、后验校准。教学反例独立构造，不能将原论文拟合律视为普遍定律 |

三个GitHub固定版本实际只读README前26行、LICENSE前7行。DPO作者仓库Apache2.0，trlx为MIT，TRL为Apache2.0；文件指纹在缓存报告。DPO入口区分SFT与偏好训练，trlx列PPO/ILQL及训练后端；TRL本次读取到横幅和更新开头，未查看训练器源码，不为其实现作核验保证。仅借鉴任务分解，不执行或复制上游程序。此前路径层级读错后改为递归定位文件，没有上游执行。

五个原创NumPy程序统一demo()返回JSON，CPython3.12.4/NumPy1.26.4实跑。所有反馈均为人工构造的数学标签或规则，未收集真人标签、调用LLM或训练GPU模型。

- reward：成对软标签[.8,.8,16/17]拟合log-odds；平移不识别、循环偏好、未覆盖回答及代理优化反例。
- rlhf：拟合奖励后以全枚举精确期望做策略梯度，正参考分布下对照闭式最优；不是PPO实现。beta=.5在3000步后仍有约.0005586最大概率误差，必须保留有限步残差，不称完全收敛。
- direct：真正优化表格DPO软标签损失，验证归一化抵消与闭式策略；未出现回答的原始logit不动，概率仍因归一化改变。
- constitution：四个原创算术回答的显式规则批评/修订，监督学习平滑频率，再将三条原则的偏好概率混合并拟合奖励；只是透明类比，不是语言模型CAI复现。选择原则仍是人为设计。
- aifeedback：显式位置偏差和风格偏差的合成评审器。交换顺序修正位置效应，不消除风格偏差；直接十档评分和蒸馏分数尺度不同，同beta不能当公平方法比较。

35独立检查首次通过：全部奖励/策略/DPO/SFT梯度有限差分、已知log-odds、KL差距恒等式、未见回答、循环偏好、原则缺失、概率混合非线性、顺序互补和评分端点/非法输入。记录actual stdout而不填预期结果。下一步完整双语正文、图及正式候选；这里不更新正文计数。
'''
 out=P/'source-evidence-013e.md';assert not out.exists();out.write_text(text)
 files=[*sorted((P/'preflight-013e').glob('*.py')),*sorted((P/'preflight-013e').glob('*.json')),P/'prototype-tests-013e-initial.txt',out,Path(__file__)]
 assert 'Ran 35 tests' in (P/'prototype-tests-013e-initial.txt').read_text() and '\nOK\n' in (P/'prototype-tests-013e-initial.txt').read_text()
 record=dict(status='passed',date='2026-09-20',reviewer='Single AI author',prototypeTests=35,initialFailures=0,environment=dict(python=platform.python_version(),numpy=np.__version__),method='Eleven selected source page images directly viewed; separately scoped extracted text. Five authored finite models and35checks; no whole-paper, human/LLM feedback or publication claim.',viewedPages=[dict(path=str(p),sha256=sha(p)) for p in pages],files={str(p.relative_to(R)):sha(p) for p in files})
 with (P/'prototype-validation-013e.json').open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
 print('013e:35 original numerical checks and11 scoped source pages recorded; production unchanged.')
if __name__=='__main__':main()
