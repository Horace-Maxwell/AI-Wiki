"""Whisper numerical input and decoding-policy contracts, without model weights.

Given Mel power and synthetic decoder diagnostics. Not waveform inference, BPE,
a Transformer implementation, or a measurement of transcription quality.
"""
import json
import numpy as np


def normalize_mel(power):
    raw=np.asarray(power)
    if np.iscomplexobj(raw):raise ValueError('Real Mel power required')
    x=np.asarray(raw,float)
    if x.ndim!=2 or x.shape[0] not in (80,128) or not 1<=x.shape[1]<=64 or not np.isfinite(x).all() or (x<0).any() or (x>1e12).any():raise ValueError('Use80 or128 bands,1–64 frames, finite powers0–1e12')
    logs=np.log10(np.maximum(x,1e-10));peak=float(logs.max());floored=np.maximum(logs,peak-8)
    return dict(features=((floored+4)/4).tolist(),log_peak=peak,dynamic_floor=peak-8)


def prefix(language='en',task='transcribe',timestamps=False):
    if language not in ('en','zh','es') or task not in ('transcribe','translate') or type(timestamps) is not bool:raise ValueError('Teaching subset: en/zh/es; transcribe/translate; boolean timestamps')
    result=['<|startoftranscript|>',f'<|{language}|>',f'<|{task}|>']
    if not timestamps:result.append('<|notimestamps|>')
    return result


def timestamp_grid(seconds):
    raw=np.asarray(seconds)
    if np.iscomplexobj(raw):raise ValueError('Real times required')
    x=np.asarray(raw,float)
    if x.ndim!=1 or not 1<=len(x)<=32 or not np.isfinite(x).all() or (x<0).any() or (x>30).any():raise ValueError('Use1–32 segment-relative times within0–30seconds')
    ticks=np.rint(x/.02).astype(int);values=ticks*.02
    return dict(ticks=ticks.tolist(),seconds=values.tolist(),error=(values-x).tolist(),rounding='nearest, midpoint ties to even; a teaching quantizer, not model predictions')


def decision(avg_logprob,no_speech_prob,compression_ratio,temperature=0.,condition_on_previous=True):
    values=[avg_logprob,no_speech_prob,compression_ratio,temperature]
    if any(isinstance(v,bool) or not isinstance(v,(int,float)) for v in values) or not np.isfinite(values).all() or not -100<=avg_logprob<=0 or not 0<=no_speech_prob<=1 or not 0<=compression_ratio<=100 or not 0<=temperature<=1 or type(condition_on_previous) is not bool:raise ValueError('Invalid bounded decoder diagnostics')
    low=avg_logprob< -1.;silent=no_speech_prob>.6;repetitive=compression_ratio>2.4
    retry=(low or repetitive) and not (silent and low)
    # Pinned implementation uses > to cancel skipping, so equality at -1 matters.
    skip=silent and not (avg_logprob> -1.)
    return dict(retry=retry,skip=skip,reset_prompt=(not skip) and ((not condition_on_previous) or temperature>.5),low_logprob=low,high_no_speech=silent,repetitive=repetitive)


def select_attempt(attempts,condition_on_previous=True):
    if not isinstance(attempts,(list,tuple)) or not 1<=len(attempts)<=6:raise ValueError('Supply1–6 synthetic attempt records')
    trace=[]
    for i,row in enumerate(attempts):
        if not isinstance(row,dict) or set(row)!={'avg_logprob','no_speech_prob','compression_ratio'}:raise ValueError('Three named decoder diagnostics required')
        temperature=i*.2;state=decision(**row,temperature=temperature,condition_on_previous=condition_on_previous);trace.append(dict(attempt=i,temperature=temperature,**state))
        if not state['retry']:break
    # A short supplied schedule is an explicit teaching configuration.
    return dict(selected=len(trace)-1,trace=trace,exhausted=bool(trace[-1]['retry']),skip=trace[-1]['skip'],reset_prompt=trace[-1]['reset_prompt'])


def demo():
    power=np.tile([1e-12,1e-4,1.,100.],(80,1));normal=normalize_mel(power);quiet=np.full((80,1),1e-8);loud=np.full((80,1),100.)
    attempts=[dict(avg_logprob=-2.,no_speech_prob=.2,compression_ratio=3.),dict(avg_logprob=-.5,no_speech_prob=.2,compression_ratio=1.2)]
    return dict(input_power_first_band=power[0].tolist(),normalized_first_band=normal['features'][0],log_peak=normal['log_peak'],dynamic_floor=normal['dynamic_floor'],silence_first_band=normalize_mel(np.zeros((80,2)))['features'][0],
                context=dict(quiet_alone=normalize_mel(quiet)['features'][0],quiet_with_loud=normalize_mel(np.hstack([quiet,loud]))['features'][0]),
                prefixes=dict(transcribe=prefix('zh'),translate=prefix('zh','translate'),timestamped=prefix('en',timestamps=True)),timestamps=timestamp_grid([0,.031,1.009,29.999,30]),
                geometry=dict(sample_rate=16000,window_samples=480000,mel_hop=160,mel_frames=3000,encoder_stride=2,encoder_frames=1500,timestamp_seconds=.02),
                attempts=select_attempt(attempts),silent=decision(-2.,.9,3.),confident=decision(-.2,.9,1.),threshold=decision(-1.,.9,1.),exhausted=select_attempt([attempts[0]]*6),prompt_boundary=[decision(-.2,.1,1.,temperature=t) for t in [.5,.6]])


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
