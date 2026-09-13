"""Compose four original 011n drafts once; preserve subsequent editorial edits."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011n'
def bi(en,zh):return dict(en=en,zh=zh)
def source(id,title,authors,url,note,year=None,kind='documentation'):
 s=dict(id=id,title=title,authors=authors,url=url,kind=kind,accessed='2026-09-13',note=note)
 if year:s['year']=year
 return s
F='https://www.audiolabs-erlangen.de/resources/MIR/FMP/'
MIR=[source('mir-fmp-overview-scoped','FMP Notebooks: overview and material licensing','Meinard Müller and contributors',F+'C0/C0.html',bi('Read overview, task directory and text/figure versus package/audio license declarations. Current page version does not establish a historical snapshot. No tutorial media reused.','读取总览、任务目录及文字/图、代码/音频许可区分；当前页版本不证明历史快照，无教程媒体复用。')),
source('mir-fmp-chroma-scoped','Log-Frequency Spectrogram and Chromagram','Meinard Müller and contributors',F+'C3/C3S1_SpecLogFreq-Chromagram.html',bi('Read pitch frequencies, logarithmic pooling and chroma definitions, harmonic and finite-window limitations; no embedded figures or recordings inspected.','读取音高频率、对数分组、色度定义、谐波和有限窗限制；未看嵌图或听录音。')),
source('mir-fmp-subsequence-scoped','Subsequence Dynamic Time Warping','Meinard Müller and contributors',F+'C7/C7S2_SubsequenceDTW.html',bi('Read formalization, initialization, recurrence and endpoint/backtracking explanation, extracted lines 5–44. Full variant and recording examples not reviewed.','读取形式化、初始化、递推、终点/回溯解释，提取5—44行；未审全部变体和录音例子。')),
source('mir-fmp-novelty-scoped','Spectral-Based Novelty','Meinard Müller and contributors',F+'C6/C6S1_NoveltySpectral.html',bi('Read log compression, positive temporal differences, accumulation and local-average discussion. Our current-frame convention and no-average version differ; no onset benchmark.','读取log压缩、正时间差分、累加及局部均值讨论；本例当前帧索引且不扣局部均值，不是起音基准。')),
source('mir-fmp-autocorrelation-scoped','Autocorrelation Tempogram','Meinard Müller and contributors',F+'C6/C6S2_TempogramAutocorrelation.html',bi('Read autocorrelation, local-window definitions, implementation opening and interpretation of metrical levels. No embedded media inspected; prototype uses global synthetic pulses.','读取自相关、局部窗定义、实现开头及节拍层级解释；未看嵌入媒体，原型为全局合成脉冲。')),
source('mir-fmp-evaluation-scoped','Evaluation Measures for Music Retrieval','Meinard Müller and contributors',F+'C7/C7S3_Evaluation.html',bi('Read relevance, precision/recall and AP/MAP definitions; identified early rounding in the rank-eight/nine swap example. No real retrieval benchmark run.','读取相关性、PR与AP/MAP定义；识别第8/9位互换示例的提前舍入，未运行真实检索基准。')),
source('mir-libfmp-ed057-matching','libfmp subsequence accumulation and traceback at ed057ba','libfmp contributors','https://github.com/groupmm/libfmp/blob/ed057ba7f884e0fb267809707b2657ca034359a6/libfmp/c7/c7s2_audio_matching.py',bi('Read lines 231–291 for free-start accumulation and diagonal-first traceback. MIT package license read; no copied or executed upstream code.','读取231—291行自由起点累积与对角优先回溯；包MIT许可已读，无上游代码复制或执行。'))]
A='https://github.com/facebookresearch/audiocraft/blob/896ec7c47f5e5d1e5aa1e4b260c4405328bf009d/'
GEN=[source('music-transformer-v3-scoped','Music Transformer: Generating Music with Long-Term Structure (v3)','Cheng-Zhi Anna Huang; Ashish Vaswani; Jakob Uszkoreit; Noam Shazeer; Ian Simon; Curtis Hawthorne; Andrew M. Dai; Matthew D. Hoffman; Monica Dinculescu; Douglas Eck','https://arxiv.org/pdf/1809.04281v3',bi('Read sections 3.1–3.4 and selected Table 1/skew passages; visually inspected PDF pages 3–4. v3 dated 2018-12-12, first submitted 2018-09-12. No listening or speed reproduction.','读取§3.1—3.4及Table1/skew局部，实看PDF3—4页；v3为2018-12-12、首投09-12，未复现听感或速度。'),2018,'paper'),
source('musicgen-v3-scoped','Simple and Controllable Music Generation (v3)','Jade Copet; Felix Kreuk; Itai Gat; Tal Remez; David Kant; Gabriel Synnaeve; Yossi Adi; Alexandre Défossez','https://arxiv.org/pdf/2306.05284v3',bi('Read sections 2.1–2.4 and selected 3.1 settings; visually inspected PDF pages 3–4. v3 dated 2024-01-30, first submitted 2023-06-08. No model, data license or listening benchmark reproduced.','读取§2.1—2.4和3.1设置局部，实看PDF3—4页；v3为2024-01-30、首投2023-06-08，未复现模型、数据许可或听感基准。'),2023,'paper'),
source('music-audiocraft-896e-patterns','AudioCraft delay patterns and validity masks at 896ec7c','AudioCraft contributors',A+'audiocraft/modules/codebooks_patterns.py',bi('Read lines 330–357 delay construction and 134–156 validity filtering. Our finite table has no BOS row; no upstream Torch execution.','读取330—357延迟构造、134—156有效位过滤；本例有限表无BOS行，未执行上游Torch。')),
source('music-audiocraft-896e-documentation','MusicGen documentation at 896ec7c','AudioCraft contributors',A+'docs/MUSICGEN.md',bi('Read lines 1–36 for architecture and opening usage/data self-description. No complete documentation, training-data audit, weights or sample listening.','读取1—36行架构及用法/数据自述开头；未通读文档、审计训练数据、下载权重或试听。')),
source('music-audiocraft-896e-licensing','AudioCraft README licensing declarations at 896ec7c','AudioCraft contributors',A+'README.md',bi('Read model entry pointers and lines 75–76 code/weight license declarations. Code MIT text read fully; LICENSE_weights opening only read, not a full licensing review.','读取模型入口及75—76行代码/权重许可声明；代码MIT全文已读，权重许可只读开头，不是完整许可审查。'))]
EQUATIONS={
'music-information-retrieval':[
r'f(p)=440\,2^{(p-69)/12},\qquad p(f)=\left\lfloor69+12\log_2\!\frac f{440}+\frac12\right\rfloor.',
r'C_{t,c}=\sum_{k\in\mathcal B_c}|S_{t,k}|^2,\qquad\mathcal B_c=\{k:f_k>0,\ 0\le p(f_k)\le127,\ p(f_k)\bmod12=c\},\qquad z_t=\frac{C_t}{\|C_t\|_2}.',
r'c_{ij}=1-\frac{x_i^\top y_j}{\|x_i\|_2\|y_j\|_2}.',
r'\begin{aligned}D_{i,0}&=\sum_{a=0}^{i}c_{a,0},&D_{0,j}&=c_{0,j},\\D_{i,j}&=c_{i,j}+\min\{D_{i-1,j-1},D_{i-1,j},D_{i,j-1}\},&&i,j>0.\end{aligned}',
r'j^*=\mathop{\arg\min}_{0\le j<M}D_{N-1,j},\qquad d^*=D_{N-1,j^*}=\sum_{(i,j)\in\mathcal P}c_{ij},\qquad d_{\mathrm{query}}=d^*/N.',
r'\Delta_t=\sum_k\max\!\left(\log(1+\gamma|S_{t,k}|)-\log(1+\gamma|S_{t-1,k}|),0\right),\qquad t\ge1.',
r'R(\ell)=\sum_{t=\ell}^{L-1}x_t x_{t-\ell},\qquad\bar R(\ell)=\frac{R(\ell)}{L-\ell},\qquad\operatorname{BPM}(\ell)=\frac{60f_\Delta}{\ell}.',
r'\operatorname{Precision}@r=\frac1r\sum_{j=1}^r\chi(j),\qquad\operatorname{AP}=\frac1R\sum_{r=1}^{M}\chi(r)\operatorname{Precision}@r\quad(R>0).'
],
'music-generation':[
r'P_\theta(y\mid c)=\prod_{t=0}^{T-1}P_\theta(y_t\mid y_{<t},c),\qquad J(\theta)=-\frac1T\sum_{t=0}^{T-1}\log P_\theta(y_t\mid y_{<t},c).',
r'Q=XW_q,\quad K=XW_k,\quad V=XW_v,\qquad s_{ij}=\frac{Q_i^\top K_j+Q_i^\top R_{\ell_{ij}}}{2}\quad(j\le i),\qquad A=\operatorname{softmax}_{\mathrm{row}}(s).',
r'H=X+AV,\qquad Z=HW_o+\mathbf1 B_c+\mathbf1 b^\top.',
r'G=\frac{P-Y}{T},\qquad\nabla_{W_o}J=H^\top G,\qquad\nabla_bJ=\sum_tG_t,\qquad\nabla_{B_c}J=\sum_tG_t.',
r'D_H=GW_o^\top,\qquad D_V=A^\top D_H,\qquad D_A=D_HV^\top.',
r'U_{ij}=\frac12 A_{ij}\left((D_A)_{ij}-\sum_k A_{ik}(D_A)_{ik}\right)\quad(j\le i).',
r'(D_Q)_i=\sum_jU_{ij}(K_j+R_{\ell_{ij}}),\qquad D_K=U^\top Q.',
r'\nabla_{R_r}J=\sum_{(i,j):\ell_{ij}=r}U_{ij}Q_i,\qquad\nabla_{W_q}J=X^\top D_Q,\quad\nabla_{W_k}J=X^\top D_K,\quad\nabla_{W_v}J=X^\top D_V.',
r'\operatorname{layout}[t+k,k]=q_{t,k},\qquad0\le t<T,\quad0\le k<K,\qquad S=T+K-1.',
r'\widehat P(q_{\mathcal G_s}\mid q_{\mathcal G_{<s}},c)=\prod_{(t,k)\in\mathcal G_s}\widehat P(q_{t,k}\mid q_{\mathcal G_{<s}},c).'
]}
SETTINGS={
'music-information-retrieval':dict(module='mir',level='intermediate',title=bi('Music information retrieval: choosing which differences to ignore','音乐信息检索：决定哪些差异可以忽略'),description=bi('Compute chroma from synthetic audio, retrieve transposed fragments with DTW and test rhythm and ranking ambiguities.','从合成音频计算色度，用DTW找回移调片段，并检验节奏与检索排名的歧义。'),sources=MIR,aliases=['music information retrieval','MIR','音乐信息检索','音乐检索','chromagram','色度图'],prerequisites=['stft','inner-product','norms'],related=['music-generation','neural-audio-codecs','mel-spectrograms'],objectives=[bi('Explain which pitch and octave information chroma preserves or removes.','解释色度保留和丢弃哪些音高/八度信息。'),bi('Derive subsequence DTW boundaries and inspect an implausible low-cost path.','推导子序列DTW边界并识别不合理低成本路径。'),bi('Distinguish novelty sample rate, periodicity and perceptual beat level.','区分新颖度采样率、周期和感知节拍层级。'),bi('Compute AP under an explicit relevance and empty-query policy.','在明确相关性及空相关政策下计算AP。')],quiz=dict(question=bi('Does zero DTW cost guarantee the correct duration and fragment boundaries?','DTW成本为0，能否保证时长和片段边界正确？'),options=[bi('No. Allowed vertical steps can align several query frames to one document frame.','不能。允许的竖直步可把多帧查询对齐到同一文档帧。'),bi('Yes. Zero feature cost uniquely determines the original recording.','能。零特征成本唯一确定原始录音。'),bi('Yes, provided the features discard octave.','能，只要特征丢掉了八度信息。')],answer=0,explanation=bi('The objective minimizes accumulated feature cost under its allowed steps; it does not impose true duration labels.','目标是在允许步型下最小化特征累计成本，没有强制真实时长标签。'))),
'music-generation':dict(module='generation',level='advanced',title=bi('Music generation: clocks, conditions and relative attention','音乐生成：时钟、条件与相对注意力'),description=bi('Train a small conditional note model, derive all attention gradients and test what delayed audio-codeword prediction assumes.','训练小型条件音符模型，推导注意力完整梯度，检验音频码字延迟预测的假设。'),sources=GEN,aliases=['music generation','音乐生成','MusicGen','Music Transformer','symbolic music generation','符号音乐生成'],prerequisites=['attention','conditional-probability','gradient-checking'],related=['music-information-retrieval','neural-audio-codecs','sampling-temperature'],objectives=[bi('Distinguish grid time, symbolic events and audio-codeword steps.','区分网格时间、符号事件与音频码字步数。'),bi('Derive a conditional relative-attention model and verify all parameter gradients.','推导条件相对注意力模型并验证全部参数梯度。'),bi('Test strict target shifting and interpret conditional sampled sequences.','检查严格目标移位并解释条件采样序列。'),bi('Count finite delay tails and expose within-group independence errors.','计算有限延迟收尾并识别组内独立假设的误差。')],quiz=dict(question=bi('How many rows does a complete four-frame, three-codebook delay table need, without BOS?','4帧、3码本的完整延迟表，无BOS时需要几行？'),options=[bi('Six: four frames plus two tail rows.','6行：4帧加2行收尾。'),bi('Four: codebook delay never changes finite length.','4行：码本延迟不改变有限长度。'),bi('Twelve: all delayed patterns must flatten every codeword.','12行：任何延迟模式都要把码字完全平铺。')],answer=0,explanation=bi('With delays zero, one and two, the final codeword lands in row five, giving six zero-based rows.','延迟0、1、2时，最后码字落在第5行，因此零起点共有6行。')))}

def main():
 for topic,data in SETTINGS.items():
  folder=D/topic
  for name in ['en.mdx','zh.mdx','metadata.json']:assert not (folder/name).exists(),'Do not overwrite composed drafts'
  metadata={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
  with (folder/'metadata.json').open('x') as out:json.dump({topic:metadata},out,ensure_ascii=False,indent=2);out.write('\n')
  for lang in ['en','zh']:
   body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1;body=body.replace('@@PROGRAM@@','```python\n'+(P/f'preflight-011n/{data["module"]}.py').read_text().rstrip()+'\n```')
   for i,equation in enumerate(EQUATIONS[topic],1):
    marker=f'@@E{i}@@';assert body.count(marker)==1;body=body.replace(marker,'$$\n'+equation+'\n$$')
   assert '@@' not in body
   front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind='concept',level=data['level'],sources=[s['id'] for s in data['sources']],version=1,review='written')
   with (folder/(lang+'.mdx')).open('x') as out:out.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
 print('Composed four original bilingual music drafts; no production registration.')
if __name__=='__main__':main()
