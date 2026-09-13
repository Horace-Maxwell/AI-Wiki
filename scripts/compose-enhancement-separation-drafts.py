"""One-time composition of original 011k bilingual bodies and tested programs.

Never overwrite composed drafts; subsequent edits must preserve prior evidence.
"""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011k'
EQUATIONS={
'speech-enhancement':[
r'y[n]=s[n]+v[n],\qquad Y=S+V,\qquad |Y|^2=|S|^2+|V|^2+2\operatorname{Re}(SV^*).',
r'\widehat D_A[f]=\frac1M\sum_{m=1}^M|V_m[f]|,\qquad \widehat D_P[f]=\frac1M\sum_{m=1}^M|V_m[f]|^2.',
r'\begin{aligned}G_{\rm mag}&=\max\!\left(1-\frac{aD_A}{A},0\right),\\G_{\rm power}&=\sqrt{\max\!\left(1-\frac{aD_P}{A^2},0\right)},\\G_{\rm plug}&=\max\!\left(1-\frac{aD_P}{A^2},0\right),\qquad \widehat S=GY.\end{aligned}',
r'\begin{aligned}J(g)&=\mathbb E|g(S+V)-S|^2=(g-1)^2P_s+g^2P_v,\\J^{\prime}(g)&=2g(P_s+P_v)-2P_s,\qquad J^{\prime\prime}(g)=2(P_s+P_v),\\g^*&=\frac{P_s}{P_s+P_v}\quad(P_s+P_v>0).\end{aligned}',
r'\begin{aligned}E_s[b]&=\sum_f w_b[f]|S[f]|^2,\quad E_y[b]=\sum_f w_b[f]|Y[f]|^2,\\g_b&=\sqrt{\frac{E_s[b]}{E_y[b]}}\quad(E_y[b]>0),\qquad r[f]=\sum_b w_b[f]\widehat g_b,\quad \sum_b w_b[f]=1.\end{aligned}',
r'\begin{aligned}w[n]&=\sin\!\left(\frac{\pi(n+1/2)}L\right),\quad H=L/2,\\z_m&=\operatorname{FFT}\big(w[n]y[mH+n]\big),\\\widehat y[t]&=\frac{\sum_m w[t-mH]\operatorname{IFFT}(G_mz_m)[t-mH]}{\sum_m w[t-mH]^2}.\end{aligned}',
r'\widetilde G_{m,f}=\max(\beta,G_{m,f}),\qquad G^{\rm out}_{m,f}=\max\big(\widetilde G_{m,f},dG^{\rm out}_{m-1,f}\big),\quad G^{\rm out}_{-1,f}=0.',
r'\operatorname{MSE}=\frac1N\sum_n(s[n]-\widehat s[n])^2,\qquad \operatorname{SNR}=10\log_{10}\frac{\sum_ns[n]^2}{\sum_n(s[n]-\widehat s[n])^2}.'
],
'source-separation':[
r'y[n]=\sum_{i=1}^K s_i[n],\qquad s_1^{\prime}[n]=s_1[n]+a[n],\quad s_2^{\prime}[n]=s_2[n]-a[n],\quad s_1^{\prime}+s_2^{\prime}=s_1+s_2.',
r'G_i^{\rm amp}=\frac{|S_i|}{\sum_j|S_j|},\qquad G_i^{\rm power}=\frac{|S_i|^2}{\sum_j|S_j|^2},\qquad \widehat S_i=G_iY.',
r'\begin{aligned}|gY-S|^2&=g^2|Y|^2-2g\operatorname{Re}(SY^*)+|S|^2,\\\frac{d}{dg}|gY-S|^2&=2g|Y|^2-2\operatorname{Re}(SY^*),\\g^*&=\frac{\operatorname{Re}(SY^*)}{|Y|^2}=\frac{|S|\cos(\theta_S-\theta_Y)}{|Y|}\quad(Y\ne0).\end{aligned}',
r'h=H(xU^\top)\in\mathbb R^{1\times D},\qquad d_i=h\odot m_i,\qquad \widehat s_i=d_iV\in\mathbb R^{1\times L}.',
r'C_{ij}=\frac1N\sum_n(e_i[n]-s_j[n])^2,\qquad J_{\rm PIT}=\min_{\pi\in\mathcal P_K}\frac1K\sum_i C_{i,\pi(i)}.',
r'\begin{aligned}\phi_b&=\left[1,f_b,f_b^2-\tfrac13,\frac{\log(1+|Y_b|)}{\log257}\right]^\top,\\z_{ib}&=W_i\phi_b,\qquad g_{ib}=\frac{\exp z_{ib}}{\sum_j\exp z_{jb}},\qquad E_{ib}=g_{ib}Y_b.\end{aligned}',
r'C_{ij}=\frac1N\sum_b c_b|E_{ib}-S_{jb}|^2,\qquad J=\frac1K\sum_i C_{i,\pi(i)},\qquad c_b\in\{1,2\}.',
r'\begin{aligned}u_{ib}=\frac{\partial J}{\partial g_{ib}}&=\frac{2c_b}{KN}\operatorname{Re}\big((g_{ib}Y_b-S_{\pi(i)b})Y_b^*\big),\\\frac{\partial J}{\partial z_{ib}}&=g_{ib}\!\left(u_{ib}-\sum_jg_{jb}u_{jb}\right),\\\frac{\partial J}{\partial W_i}&=\sum_b\frac{\partial J}{\partial z_{ib}}\phi_b^\top.\end{aligned}',
r'\alpha=\frac{e^\top s}{s^\top s},\qquad p=\alpha s,\qquad r=e-p,\qquad \operatorname{SI-SDR}=10\log_{10}\frac{\|p\|_2^2}{\|r\|_2^2}.'
]}
SETTINGS={
'speech-enhancement':('enhancement','intermediate',{'en':'Speech enhancement: subtracting noise without losing the signal','zh':'语音增强：减掉噪声，怎样保住目标信号'}, {'en':'Derive three spectral gains, reconstruct waveforms, and test calibration, phase and measurement assumptions.','zh':'推导三种频谱增益，实际重建波形，并检验校准、相位与误差度量的假设。'}),
'source-separation':('separation','advanced',{'en':'Audio source separation: masks, assignments and recovered waveforms','zh':'音源分离：掩码、指派与恢复的波形'},{'en':'Train a small waveform separator, derive phase-sensitive masks and PIT gradients, and test track consistency and SI-SDR.','zh':'训练小波形分离器，推导相位敏感掩码与PIT梯度，检验轨道一致性和SI-SDR。'})}
def main():
    for topic,(name,level,titles,descriptions) in SETTINGS.items():
        folder=D/topic;meta=json.loads((folder/'metadata.json').read_text())[topic];code=(P/f'preflight-011k/{name}.py').read_text()
        for lang in ['en','zh']:
            path=folder/(lang+'.mdx');assert not path.exists(),'Do not overwrite existing drafts'
            body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1
            body=body.replace('@@PROGRAM@@','```python\n'+code.rstrip('\n')+'\n```')
            for i,equation in enumerate(EQUATIONS[topic],1):
                marker=f'@@E{i}@@';assert body.count(marker)==1;body=body.replace(marker,'$$\n'+equation+'\n$$')
            assert '@@' not in body
            front=dict(topic=topic,locale=lang,title=titles[lang],description=descriptions[lang],kind='concept',level=level,sources=[s['id'] for s in meta['sources']],version=1,review='written')
            with path.open('x') as out:out.write('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
    print('Composed four original bilingual drafts; no production or review registration.')
if __name__=='__main__':main()
