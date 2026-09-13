"""Render 011l figures from actual bilingual MDX, preserving numeric snapshots."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',R/'scripts/render-audio-foundations-examples.py');audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,plot,series=audio.bi,audio.plot,audio.series
TOPICS=('text-to-speech','vocoder','wavenet','tacotron')
def grid(values,columns,xen,xzh,yen,yzh,rows=None,signed=False):
    a=np.asarray(values)
    return dict(values=a.tolist(),rows=list(range(len(a))) if rows is None else list(rows),columns=list(columns),flip=False,signed=signed,xlabel=bi(xen,xzh),ylabel=bi(yen,yzh))
def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown synthesis topic')
    def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011l/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},metrics={},plots={},grids={},scope='Original bounded computations from the article; synthetic examples, no natural-speech or listening benchmark.')
    r=d['result'];n=d['numbers'];v=d['metrics'];p=d['plots'];g=d['grids']
    if topic=='text-to-speech':
        p['loss']=plot(range(0,151,15),[series('loss',r['training']['history'],'Log1p duration objective','log1p时长目标')],[0,150,0,1.9],bi('Gradient updates','梯度更新步数'),bi('Squared log residual + regularization','对数残差平方 + 正则项'))
        p['durations']=plot(range(9),[series('normal',r['normal']['counts'],'Multiplier 1','乘子1'),series('fast',r['fast']['counts'],'Multiplier 0.5','乘子0.5',TEAL)],[0,8,0,7],bi('Phone index / declared toy units','音素索引 / 声明的小词典单元'),bi('Rounded duration / frames','舍入后时长 / 帧'))
        for key in ['forward','reverse']:
            q=r['alignments'][key];g[key]=grid(np.eye(4)[q['path']],range(4),'Phone index','音素索引','Frame index','帧索引');v[key]=q['focus']
        n.update(normal_frames=r['normal']['boundaries'][-1],fast_frames=r['fast']['length'],half_up_frames=len(r['half_up']['indices']),deleted_phone_count=r['missing_phone'][0],backward_steps=r['alignments']['reverse']['backward_steps'],initial=r['training']['first'],final=r['training']['last'])
    elif topic=='vocoder':
        s=r['source_filter'];p['wave']=plot(range(128),[series('low',s['low'][:128],'Excitation F0 125 Hz','激励F0 125Hz'),series('high',s['high'][:128],'Excitation F0 250 Hz','激励F0 250Hz',TEAL)],[0,127,-1,1],bi('Sample index / first 128 at 8 kHz','样本索引 / 8kHz下前128点'),bi('Output amplitude / peak normalized','输出幅度 / 峰值归一化'))
        ids,w=m.geometry(64,32,8);den=np.zeros(64);np.add.at(den,ids.ravel(),np.broadcast_to(w*w,ids.shape).ravel())
        p['coverage']=plot(range(64),[series('squared',den,'Sum of squared windows','平方窗之和')],[0,63,0,2.5],bi('Sample index / circular 64-point example','样本索引 / 循环64点例子'),bi('Overlap normalization weight','重叠归一化权重'))
        p['loss']=plot(range(41),[series('loss',r['recovery']['history'],'Magnitude MSE','幅度MSE')],[0,40,0,.45],bi('Griffin-Lim iterations / no momentum','Griffin-Lim迭代 / 无动量'),bi('Mean squared magnitude residual','幅度残差均方'))
        x=np.asarray(s['low']);p['sign']=plot(range(64),[series('positive',x[:64],'x / original synthetic signal','x / 原合成信号'),series('negative',-x[:64],'-x / sign-flipped signal','-x / 变号信号',ORANGE)],[0,63,-1,1],bi('Sample index / first 64','样本索引 / 前64点'),bi('Amplitude / equal STFT magnitudes','幅度 / STFT幅度相同'))
        n.update(max_pole=max(s['pole_radii']),roundtrip=r['roundtrip_error'],initial=r['recovery']['history'][0],final=r['recovery']['history'][-1],waveform_mse=r['recovery']['waveform_mse'],other_seed_mse=r['recovery']['other_seed_mse'],sign_error=r['recovery']['sign_flipped_magnitude_error'],sign_wave_mse=float(np.mean((x+x)**2)))
    elif topic=='wavenet':
        x=np.linspace(-1,1,65);compressed=m.mu_transform(x);codes=m.quantize(x);qgrid=2*codes/15-1
        p['companding']=plot(x,[series('compressed',compressed,'Before grid rounding','网格舍入前'),series('grid',qgrid,'After 16-grid rounding','16格舍入后',TEAL)],[-1,1,-1,1],bi('Normalized waveform value','归一化波形值'),bi('Compressed coordinate / mu 255','压扩坐标 / mu为255'))
        inputs=list(range(48,56));outputs=list(range(48,64));parameters={k:np.asarray(v) for k,v in r['parameters'].items()};base=m.objective(r['codes'],parameters)['logits'];dependencies=[]
        for index in inputs:
            altered=np.array(r['codes']);altered[index]=(altered[index]+3)%16;delta=np.max(abs(m.objective(altered,parameters)['logits']-base),axis=1);dependencies.append((delta[outputs]>1e-12).astype(float))
        g['dependency']=grid(np.array(dependencies).T,inputs,'Perturbed input code index','被扰动的输入代码索引','Prediction index','预测索引',rows=outputs)
        hist=r['training_history'];p['loss']=plot(range(0,251,10),[series('learned',hist,'Same-pattern training NLL','同模式训练NLL'),series('uniform',np.full(len(hist),np.log(16)),'Uniform 16-class NLL','均匀16类NLL',ORANGE)],[0,250,0,3],bi('Gradient updates','梯度更新步数'),bi('Mean NLL / nats per sample','平均NLL / nats每样本'))
        p['sample']=plot(range(48),[series('sample',r['sampled_wave'],'Generated / seed 9','生成结果 / 种子9',TEAL)],[0,47,-1,1],bi('Generated sample index','生成采样点索引'),bi('Decoded waveform amplitude','解码波形幅度'))
        n.update(zero_code=int(m.quantize([0])[0]),grid_zero=1/15,decoded_zero=float(m.decode([8])[0]),initial=r['training_first'],final=r['training_last'],past_change=r['causal']['maximum_change_at_or_before'],affected=len(r['causal']['changed_output_positions']))
    else:
        mel=np.array(r['mel_target']);packed=m.pack(mel);g['targets']=grid(packed['padded'],range(2),'Synthetic acoustic feature','合成声学特征','Target frame index','目标帧索引')
        g['attention']=grid(r['teacher']['attention'],range(3),'Fixed memory index','固定记忆索引','Teacher-forced decoder step','教师强制解码步')
        p['loss']=plot(range(0,201,10),[series('loss',r['training_history'],'Paired mean L1 objectives','两个平均L1目标')],[0,200,0,.8],bi('Gradient updates','梯度更新步数'),bi('Synthetic acoustic L1 objective','合成声学L1目标'))
        p['feedback']=plot(range(4),[series('teacher',np.array(r['teacher']['feedback'])[:,0],'Reference feedback','真实反馈'),series('inference',np.array(r['inference']['feedback'])[:,0],'Predicted feedback','预测反馈',TEAL)],[0,3,-.2,1],bi('Decoder step / GO is step 0','解码步 / 第0步为GO'),bi('Feedback feature 0 / synthetic units','反馈特征0 / 合成单位'))
        p['mel']=plot(range(8),[series('teacher',np.array(r['teacher']['mel'])[:,0],'Teacher-forced output','教师强制输出'),series('inference',np.array(r['inference']['mel'])[:,0],'Generated output','生成输出',TEAL)],[0,7,-.2,1],bi('Output frame index / feature 0 only','输出帧索引 / 只显示特征0'),bi('Synthetic acoustic value','合成声学值'))
        n.update(original_frames=r['original_frames'],padded_frames=r['padded_frames'],groups=len(packed['blocks']),padding=r['padding'],initial=r['training_first'],final=r['training_last'],future_weight=float(m.smoother(8)[1,2]))
    return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
    titles={'text-to-speech':('Words need timing','词语需要时长'),'vocoder':('Magnitude is not phase','幅度不是相位'),'wavenet':('Predict from the past','用过去预测下一点'),'tacotron':('Follow the frame groups','跟着帧组走')}
    c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose
    def number(k,en,cn):c.number(d,k,en,cn)
    def chart(k):c.chart(k,d['plots'][k])
    def heat(k):c.grid(k,d['grids'][k])
    if topic=='text-to-speech':
        c.para(t('Invented input: Read 12. Cardinal mode chooses twelve; digit mode chooses one two. The read pronunciation is supplied, not inferred.','虚构输入Read 12。基数模式选twelve，逐位模式选one two；read读法由外部给定，并非模型理解。'))
        c.para('R / IY / D / T / W / EH / L / V / PAUSE','mono')
        c.heading('Learn the durations','学习时长');chart('loss');number('initial','Initial objective','初始目标');number('final','Final objective','最终目标')
        c.para(t('Nine toy units; vowel/consonant/pause targets 4/2/6 frames. A regularized linear log1p model, not FastSpeech.','九个教学单元，元音/辅音/停顿目标4/2/6帧；带正则的log1p线性模型，不是FastSpeech。'))
        c.heading('Rounding changes length','舍入改变长度');chart('durations');number('normal_frames','Frames / multiplier 1','帧数 / 乘子1');number('fast_frames','Frames / multiplier 0.5','帧数 / 乘子0.5')
        c.para(t('Half-up example: [2,2,3,1] x 0.5 gives [1,1,2,1]. Per-phone rounding differs from rounding a total.','半数向上例子：[2,2,3,1]乘0.5得到[1,1,2,1]；逐音素舍入不同于总长舍入。'));number('half_up_frames','Half-up example / frames','半数向上例子 / 帧');number('deleted_phone_count','Duration 0.4 x 0.5 / frames','时长0.4乘0.5 / 帧')
        c.heading('Same focus, wrong order','集中度相同，顺序错误');heat('forward');c.metric(t('Forward focus','正向focus'),d['metrics']['forward'],1,'forward');heat('reverse');c.metric(t('Reverse focus','反向focus'),d['metrics']['reverse'],1,'reverse',ORANGE);number('backward_steps','Reverse path / backward moves','反向路径 / 后退次数')
        c.para(t('Both paths assign [2,1,2,1] frames and score focus 1 on a 0–1 scale. Focus tests concentration, not order. No waveform is generated.','两路径都分配[2,1,2,1]帧，focus均为1，标尺0—1。focus检查集中度而非顺序；此程序不生成波形。'))
    elif topic=='vocoder':
        c.para(t('512 synthetic samples at 8 kHz. Same resonators: 700,1100,2500 Hz; widths 100,120,180 Hz. Only excitation F0 changes.','8kHz下512个合成采样点。共振器中心700、1100、2500Hz，带宽100、120、180Hz；只改变激励F0。'));chart('wave');number('max_pole','Largest pole radius','最大极点半径')
        c.para(t('Each cascade is peak normalized. The first 128 samples include a startup transient; amplitude is not physical loudness.','每个串联系统都做峰值归一化。前128点包含启动瞬态，幅度不是物理响度。'))
        c.heading('Why squared windows?','为什么是平方窗？');chart('coverage');number('roundtrip','Complex-STFT roundtrip error','复STFT往返误差')
        c.para(t('Sine window 32, hop 8, circular frames. Coverage example N=64; reported roundtrip uses the 512-point signal.','32点正弦窗、8点步长、循环帧。覆盖例子N=64；所报往返误差使用512点信号。'))
        c.heading('Fit the magnitude','拟合幅度');chart('loss');number('initial','Initial magnitude MSE','初始幅度MSE');number('final','Final magnitude MSE','最终幅度MSE');number('waveform_mse','Waveform MSE / seed 3','波形MSE / 种子3');number('other_seed_mse','Waveform MSE / seed 8','波形MSE / 种子8')
        c.para(t('No momentum. Magnitude and waveform errors measure different objects; neither is a listening score.','没有动量。幅度与波形误差比较不同对象，均不是听感评分。'))
        c.heading('Identical magnitudes','相同的幅度');chart('sign');number('sign_error','Max magnitude difference','幅度最大差');number('sign_wave_mse','Waveform MSE / x versus -x','波形MSE / x与-x')
        c.para(t('x and -x share every STFT magnitude in exact arithmetic. Phase remains ambiguous even at zero magnitude error.','精确算术下x与-x的所有STFT幅度都相同；即使幅度误差为零，相位仍不唯一。'))
    elif topic=='wavenet':
        c.para(t('Original scalar gated model: 3 layers, dilations 1,2,4 and 49 parameters. Teaching alphabet Q=16, not the paper’s 256.','原创标量门控模型：3层、扩张率1、2、4，共49参数。教学类别Q=16，不是原论文的256类。'));chart('companding');number('zero_code','Exact zero maps to code','精确零映射到代码');number('grid_zero','Its compressed grid value','对应的压扩网格值');number('decoded_zero','Its waveform value','对应的波形值')
        c.para(t('The curve joins 65 computed points. The nearest-grid quantizer itself is discontinuous; connecting lines are not extra output levels.','曲线连接65个计算点。最近格量化器本身不连续，图中连线不是额外输出等级。'))
        c.heading('Perturb one input','扰动一个输入');heat('dependency');number('past_change','Change at/before input 50','输入50及更早预测变化');number('affected','Affected predictions / input 50','输入50影响的预测数')
        c.para(t('A colored cell means logits changed by more than 1e-12. Input 50 affects predictions 51–58. Left shifting excludes the present target.','色块表示logit变化超过1e-12。输入50影响预测51—58，左移排除了当前目标。'))
        c.heading('Fit a repeated pattern','拟合重复模式');chart('loss');number('initial','Initial training NLL','初始训练NLL');number('final','Final training NLL','最终训练NLL')
        c.para(t('96 sine samples; period 8, amplitude 0.7. Training loss on the same pattern, not held-out speech.','96点正弦，周期8、幅度0.7；这是同一模式的训练损失，不是留出语音评测。'))
        c.heading('Sample sequentially','逐点采样');chart('sample');c.para(t('Seed 9, temperature 1. Each new code enters the next history. This example recomputes prefixes and has no text conditioning.','种子9、温度1。每个新代码进入后续历史；本例重算前缀，没有文本条件。'))
    else:
        c.para(t('Three fixed memory vectors; two synthetic acoustic features. Reduction factor 2 packs seven target frames into four groups.','三个固定记忆向量、两个合成声学特征；缩减因子2，把七个目标帧装进四组。'));heat('targets');number('original_frames','Reference frames','参考帧');number('padded_frames','Frames after padding','填充后帧');number('groups','Decoder groups','解码组');number('padding','Appended zero frames','追加零帧')
        c.para(t('Zero-based rows 0–1,2–3,4–5,6–7 form groups. Row 7 is padding and contributes to both losses.','零起点行0—1、2—3、4—5、6—7分别成组；第7行是填充，仍参与两个损失。'))
        c.heading('Attention is learned','注意力参与学习');heat('attention');c.para(t('Actual final teacher-forced weights; each row sums to 1. Fixed memory/query components replace CBHG/GRUs; sharpness alone does not prove order.','实际最终教师强制权重，每行和为1。固定记忆/查询替代CBHG/GRU；仅凭尖锐程度不能证明顺序。'))
        c.heading('Two acoustic objectives','两个声学目标');chart('loss');number('initial','Initial paired L1','初始双L1');number('final','Final paired L1','最终双L1')
        c.heading('Feedback changes the path','反馈改变后续输出');chart('feedback');chart('mel');number('future_weight','Postprocess future-neighbor weight','后处理未来邻帧权重')
        c.para(t('Training feedback: GO then reference frames 2,4,6 (one-based). Inference uses predicted last frames. The postprocessor may use the decoded next frame.','训练反馈：GO再真实第2、4、6帧（一为起点）；推理用预测末帧。后处理可以使用已解码的下一帧。'))
        c.para(t('Four externally limited decoding steps, no learned stop gate. Two synthetic features are not an actual mel spectrogram; no waveform or MOS study.','外部限定四个解码步，没有学习式停止门。两个合成特征不是真实Mel频谱，也没有波形或MOS研究。'))
    c.para(t('Computed teaching example; assumptions, complete code and exercises accompany the article.','实际计算的教学例子；假设、完整程序和练习见正文。'));return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        current=compute(topic,args.production);folder=R/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            d=json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(current,d):raise ValueError('Preserve earlier computed data: '+topic)
        else:
            d=current
            with path.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
        # Render the preserved snapshot, not insignificant last-bit FFT variation.
        for lang in ['en','zh']:
            for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVG variants')
if __name__=='__main__':main()
