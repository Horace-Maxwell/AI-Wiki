"""Bounded digital audio statistics, signed quantization and PCM16 WAV encoding.

RMS dBFS uses amplitude reference 1. It is not calibrated sound-pressure level.
"""
import io
import json
import wave
import numpy as np


def signal(values):
    raw=np.asarray(values)
    if np.iscomplexobj(raw):raise ValueError('Real audio is required')
    x=np.asarray(raw,dtype=float)
    if x.ndim==1:x=x[:,None]
    if x.ndim!=2 or not 1<=len(x)<=16000 or not 1<=x.shape[1]<=2 or not np.isfinite(x).all() or np.max(np.abs(x))>8:
        raise ValueError('Use 1–16000 frames, 1–2 channels and finite amplitude within ±8')
    return x.copy()


def stats(values):
    x=signal(values);mean=x.mean(axis=0);rms=np.sqrt(np.mean(x*x,axis=0));variance=np.mean((x-mean)**2,axis=0)
    return dict(frames=len(x),channels=x.shape[1],mean=mean.tolist(),population_variance=variance.tolist(),
                rms=rms.tolist(),peak=np.max(np.abs(x),axis=0).tolist(),energy=np.sum(x*x,axis=0).tolist(),
                rms_dbfs=[float(20*np.log10(v)) if v>0 else None for v in rms],silence=(rms==0).tolist())


def quantize(values,bits=16):
    x=signal(values)
    if type(bits) is not int or not 2<=bits<=16:raise ValueError('Bits must be 2–16')
    scale=2**(bits-1);rounded=np.rint(x*scale);q=np.clip(rounded,-scale,scale-1).astype(np.int64);decoded=q/scale
    return dict(bits=bits,step=1/scale,integers=q.tolist(),decoded=decoded.tolist(),
                saturated=int(np.count_nonzero(rounded!=q)),max_error=float(np.max(np.abs(decoded-x))),
                mse=float(np.mean((decoded-x)**2)),rounding='nearest with ties to even; signed grid, clipping before integer conversion')


def pcm16(values,rate=8000):
    if type(rate) is not int or not 1<=rate<=48000:raise ValueError('Rate must be 1–48000 samples/second')
    x=signal(values);q=np.asarray(quantize(x,16)['integers'],dtype='<i2');buffer=io.BytesIO()
    with wave.open(buffer,'wb') as writer:
        writer.setnchannels(x.shape[1]);writer.setsampwidth(2);writer.setframerate(rate);writer.writeframes(q.tobytes(order='C'))
    return buffer.getvalue()


def demo():
    rate=8000;x=.5*np.sin(2*np.pi*500*np.arange(64)/rate);stereo=np.column_stack([x,-x]);data=pcm16(stereo,rate)
    with wave.open(io.BytesIO(data),'rb') as reader:header=dict(channels=reader.getnchannels(),sample_width=reader.getsampwidth(),rate=reader.getframerate(),frames=reader.getnframes())
    return dict(rate=rate,frequency=500,samples=x.tolist(),tone=stats(x),offset=stats(x+.2),
                stereo=stats(stereo),mono_average=stats(stereo.mean(axis=1)),quant8=quantize(x,8),
                clipping=quantize(3*x,16),endpoint=quantize([-1.,1.],16),wav=dict(bytes=len(data),header=header),
                silence=stats(np.zeros(8)))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
