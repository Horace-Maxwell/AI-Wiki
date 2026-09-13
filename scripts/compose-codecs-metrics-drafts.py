"""Compose 011m bilingual original manuscripts once, preserving later edits."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011m'
def bi(en,zh):return dict(en=en,zh=zh)
def source(id,title,authors,url,kind,en,zh,year=None):
    s=dict(id=id,title=title,authors=authors,url=url,kind=kind,accessed='2026-09-13',note=bi(en,zh))
    if year:s['year']=year
    return s
BASE='https://github.com/facebookresearch/encodec/blob/0e2d0aed29362c8e8f52494baf3e6f99056b214f/encodec/'
CODEC=[
source('codec-soundstream-v1-scoped','SoundStream: An End-to-End Neural Audio Codec (v1)','Neil Zeghidour; Alejandro Luebs; Ahmed Omran; Jan Skoglund; Marco Tagliasacchi','https://arxiv.org/pdf/2107.03312v1','paper','Read and visually inspected PDF pages 4–5: architecture, Algorithm 1, rate arithmetic, EMA and prefix dropout. First submitted 2021-07-07. No full training or performance reproduction.','实际核看PDF4—5页：架构、算法1、码率、EMA和前缀dropout；首投2021-07-07，未复现完整训练或成绩。',2021),
source('codec-encodec-v1-scoped','High Fidelity Neural Audio Compression (v1)','Alexandre Défossez; Jade Copet; Gabriel Synnaeve; Yossi Adi','https://arxiv.org/pdf/2210.13438v1','paper','Read sections 3.1–3.2 and opening 3.3, selected loss/commitment/balancer passages; visually inspected PDF page 4. First submitted 2022-10-24. Textual layer-count discrepancy retained; no listening or speed reproduction.','读取§3.1—3.2、3.3开头及损失/commitment/balancer局部，实看PDF4页；首投2022-10-24。保留层数文本出入，未复现听感或速度。',2022),
source('codec-encodec-0e2d-quantizer','EnCodec residual quantizer at 0e2d0ae','EnCodec contributors',BASE+'quantization/core_vq.py','documentation','Read lines 203–232 and 290–347: EMA, STE, commitment and residual-loop training warning. Code MIT license read; weights not separately licensed-checked. No code copied or executed.','读取203—232、290—347行的EMA、STE、commitment及残差训练警告；代码MIT已读，权重许可未单核；无复制或运行。'),
source('codec-encodec-0e2d-bandwidth','EnCodec bandwidth and penalty wrapper at 0e2d0ae','EnCodec contributors',BASE+'quantization/vq.py','documentation','Read lines 46–106 for per-layer rate, active count and mean penalty. This differs from the paper stage sum. No upstream training executed.','读取46—106行每层码率、活动数与penalty均值，区分论文跨层求和；未运行上游训练。'),
source('codec-encodec-0e2d-compress','EnCodec compression write path at 0e2d0ae','EnCodec contributors',BASE+'compress.py','documentation','Read lines 40–82 for model encoding, metadata, optional scale and fixed-bit versus arithmetic coding. Full decoder not read or executed.','读取40—82行编码、元数据、可选scale及定长/算术编码；未读完整解码或运行。'),
source('codec-encodec-0e2d-binary','EnCodec binary header and bit packer at 0e2d0ae','EnCodec contributors',BASE+'binary.py','documentation','Read lines 1–108; executable struct order differs from a comment. AWC1 is an original incompatible teaching format. No upstream implementation copied.','读取1—108行；实际struct顺序与注释有出入。AWC1为原创不兼容教学格式，无上游实现复制。')]
J='https://github.com/jitsi/jiwer/blob/2227002889f20f3fb19d523eeb322732cb67b431/'
METRICS=[
source('speech-metrics-jiwer-2227-readme','jiwer metric and empty-reference conventions at 2227002','jiwer contributors',J+'README.md','documentation','Read README in full for metrics and version 4 empty-reference rules. Apache 2 license opening only read. Original example uses None for zero reference length; no upstream code copied or executed.','README全读，核指标和v4空参考约定；Apache2许可仅开头。本例零参考长返回None，无复制或运行上游。'),
source('speech-metrics-jiwer-2227-process','jiwer edit aggregation at 2227002','jiwer contributors',J+'src/jiwer/process.py','documentation','Read lines 175–215 and 230–255: RapidFuzz alignment and H/S/D/I corpus aggregation. Our unit-cost tie policy is explicit and not an exact alignment replica.','读取175—215、230—255行RapidFuzz对齐与H/S/D/I语料聚合；本例明确破平局政策，不声称逐项对齐复制。'),
source('speech-metrics-stoi-2010-scoped','A Short-Time Objective Intelligibility Measure for Time-Frequency Weighted Noisy Speech','Cees H. Taal; Richard C. Hendriks; Richard Heusdens; Jesper Jensen','https://ceestaal.nl/Taal%282010%29.pdf','paper','Read selected introduction/preprocessing and visually inspected PDF page 2 (printed 4215), equations 1–5 and clipping footnote. Supplied-envelope component only; no full STOI or reported performance reproduction.','读取引言/预处理局部，实看PDF2页（印刷4215）式1—5和裁剪脚注；仅给定包络组件，未复现完整STOI或成绩。',2010),
source('speech-metrics-dnsmos-p835-v1-scoped','DNSMOS P.835: A Non-Intrusive Perceptual Objective Speech Quality Metric to Evaluate Noise Suppressors (v1)','Chandan K A Reddy; Vishak Gopal; Ross Cutler','https://arxiv.org/pdf/2110.01763v1','paper','Visually inspected PDF page 2, sections 2–3 and opening 4.1: SIG/BAK/OVRL, human labels and prediction. No full ITU P.835 text obtained, model run or real listening study.','实看PDF2页§2—3及4.1开头：SIG/BAK/OVRL、人评标签与预测。未取得ITU规范全文、运行模型或真人听测。',2021)]
EQUATIONS={
'neural-audio-codecs':[
r'Z=XE,\qquad\widehat X=\widehat ZD,\qquad E\in\mathbb R^{4\times2},\quad D\in\mathbb R^{2\times4}.',
r'r_0=z,\quad c_\ell=\mathop{\arg\min}_{0\le k<K}\|r_{\ell-1}-b_{\ell,k}\|_2^2,\quad r_\ell=r_{\ell-1}-b_{\ell,c_\ell},\quad\widehat z=\sum_{\ell=1}^L b_{\ell,c_\ell}.',
r'b_{\ell,0}=0\quad\Longrightarrow\quad\|r_\ell\|_2^2=\min_k\|r_{\ell-1}-b_{\ell,k}\|_2^2\le\|r_{\ell-1}\|_2^2.',
r'R_{\mathrm{indices}}=f_zL\log_2K,\qquad f_z=\frac{f_s}{\text{stride}}\qquad(K\text{ a power of two}).',
r'Q_{\mathrm{ST}}(Z)=Z+\operatorname{sg}(\widehat Z-Z),\qquad\frac{\partial Q_{\mathrm{ST}}}{\partial Z}\mathrel{\widehat=}I.',
r'J=\frac{\|Q_{\mathrm{ST}}D-X\|_F^2}{4T}+\beta\frac{\|Z-\operatorname{sg}(\widehat Z)\|_F^2}{2T}.',
r'G=\frac{2(\widehat ZD-X)}{4T},\qquad\nabla_DJ=\widehat Z^\top G,\qquad\widetilde\nabla_EJ=X^\top\!\left(GD^\top+\frac{2\beta(Z-\widehat Z)}{2T}\right).',
r'B=12+\left\lceil\frac{\lceil N/4\rceil L\cdot2}{8}\right\rceil\ \text{bytes},\qquad R_{\mathrm{packet}}=\frac{8B}{N/8000}\ \text{bit/s}.'
],
'speech-metrics':[
r'C(i,j)=\min\!\left\{C(i-1,j-1)+\mathbf1[r_i\ne h_j],\ C(i-1,j)+1,\ C(i,j-1)+1\right\}.',
r'\operatorname{WER}=\frac{S+D+I}{n}\quad(n>0),\qquad H+S+D=n,\qquad H+S+I=m.',
r'\operatorname{WER}_{\mathrm{pooled}}=\frac{\sum_i e_i}{\sum_i n_i},\qquad\operatorname{WER}_{\mathrm{macro}}=\frac1{|\mathcal I_+|}\sum_{i\in\mathcal I_+}\frac{e_i}{n_i},\qquad\operatorname{SER}=\frac1M\sum_i\mathbf1[e_i>0].',
r'J_t\overset{\mathrm{iid}}\sim\operatorname{Uniform}\{1,\ldots,S\},\qquad\Delta^*=\frac{\sum_{t=1}^S(a_{J_t}-b_{J_t})}{\sum_{t=1}^S n_{J_t}}.',
r'\alpha=\frac{\|x\|_2}{\|y\|_2},\qquad u_n=\min\!\left(\alpha y_n,(1+10^{-\beta/20})x_n\right),\qquad\beta<0.',
r'd=\frac{(x-\bar x\mathbf1)^\top(u-\bar u\mathbf1)}{\|x-\bar x\mathbf1\|_2\,\|u-\bar u\mathbf1\|_2}.',
r'\bar u_k=\frac1{LM}\sum_{i=1}^L\sum_{j=1}^M u_{i,j,k},\qquad\bar\delta_k=\frac1L\sum_{i=1}^L\left[\frac1M\sum_{j=1}^M(u^{A}_{i,j,k}-u^{B}_{i,j,k})\right].'
]}
SETTINGS={
'neural-audio-codecs':dict(module='codec',level='advanced',title=bi('Neural audio codecs: from learned vectors to transmitted bytes','神经音频编解码：从学到的向量到传输的字节'),description=bi('Train a small residual-quantized codec, check surrogate gradients and pack a real bitstream with explicit overhead.','训练残差量化小编解码器，核验替代梯度，实际打包码流并计算额外开销。'),sources=CODEC,aliases=['neural audio codec','神经音频编解码','神经音频编码','EnCodec','SoundStream','residual vector quantization','RVQ'],prerequisites=['sampling-aliasing','gradient-checking','kmeans'],related=['vocoder','speech-metrics','autoencoders'],objectives=[bi('Compute payload rate separately from packet and model overhead.','分开计算索引率、包头与模型开销。'),bi('Derive residual quantization and distinguish latent from decoded distortion.','推导残差量化，区分潜空间与解码失真。'),bi('Check genuine decoder derivatives and anchored encoder surrogate gradients.','核对解码器真实导数与编码器锚定替代梯度。'),bi('Encode and decode an explicit bounded binary format.','编码和解码具有明确边界的二进制格式。')],quiz=dict(question=bi('Why does the one-layer 128-sample example have 10 kbps packet rate despite 4 kbps nominal rate?','单层128点例子为什么名义4 kbps、实际包率却为10 kbps？'),options=[bi('The 12-byte header adds overhead to an 8-byte payload representing 16 ms.','16毫秒声音的8字节负载还需加12字节头。'),bi('Every two-bit index secretly needs five bits.','每个2比特编号实际上都需要5比特。'),bi('The receiver automatically downloads all 192 model bytes inside each packet.','每包自动含接收端需要的全部192字节模型。')],answer=0,explanation=bi('Twenty bytes over 0.016 seconds gives 10,000 bit/s. The shared model is still outside this packet.','20字节除以0.016秒得10,000 bit/s；共享模型仍在包外。'))),
'speech-metrics':dict(module='metrics',level='intermediate',title=bi('Evaluating speech systems: denominators, envelopes and listeners','语音系统评测：分母、包络与听者'),description=bi('Explain WER ranking reversals, paired cluster resampling, envelope correlation and separate listening dimensions.','解释WER排名反转、配对簇重采样、包络相关与分维度听感评分。'),sources=METRICS,aliases=['speech evaluation','语音系统评测','WER','word error rate','词错误率','STOI','DNSMOS','MOS'],prerequisites=['speech-recognition','bootstrap','model-evaluation'],related=['speech-enhancement','text-to-speech','neural-audio-codecs'],objectives=[bi('Specify edit costs, normalization and empty-reference policy before scoring.','评分前明确编辑成本、归一化和空参考政策。'),bi('Compute pooled and macro WER and explain a ranking reversal.','计算pooled与macro WER并解释排名反转。'),bi('Keep paired systems and speaker clusters intact during resampling.','重采样时保留系统配对和说话人簇。'),bi('Distinguish envelope components, predicted scores and actual human ratings.','区分包络组件、预测分数和真实人评。')],quiz=dict(question=bi('What explains opposite pooled and macro WER rankings on the same outputs?','相同输出的pooled与macro WER排名相反，原因是什么？'),options=[bi('They assign different weights to long and short reference sentences.','它们对长短参考句赋予不同权重。'),bi('WER must be a probability and cannot exceed one.','WER一定是概率，不能大于1。'),bi('Macro averaging changes the recognizer transcripts.','macro平均会改写识别器的转写。')],answer=0,explanation=bi('Pooled WER aggregates edits over reference words; macro averages the defined sentence rates equally.','pooled按参考词汇总编辑，macro将有定义的句级错误率等权平均。')))}

def main():
    for topic,data in SETTINGS.items():
        folder=D/topic
        for name in ['en.mdx','zh.mdx','metadata.json']:assert not (folder/name).exists(),'Do not overwrite composed drafts'
        metadata={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
        with (folder/'metadata.json').open('x') as out:json.dump({topic:metadata},out,ensure_ascii=False,indent=2);out.write('\n')
        for lang in ['en','zh']:
            body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1
            body=body.replace('@@PROGRAM@@','```python\n'+(P/f'preflight-011m/{data["module"]}.py').read_text().rstrip()+'\n```')
            for i,equation in enumerate(EQUATIONS[topic],1):
                marker=f'@@E{i}@@';assert body.count(marker)==1;body=body.replace(marker,'$$\n'+equation+'\n$$')
            assert '@@' not in body
            front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind='concept',level=data['level'],sources=[s['id'] for s in data['sources']],version=1,review='written')
            with (folder/(lang+'.mdx')).open('x') as out:out.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
    print('Composed four original bilingual drafts; no production registration.')
if __name__=='__main__':main()
