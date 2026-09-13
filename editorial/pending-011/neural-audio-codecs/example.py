"""Original tiny learned block codec with two residual quantizers.

Linear encoder/decoder; Lloyd codebook updates with a fixed zero entry.
One straight-through surrogate at the total quantized vector, not an exact
derivative of a discrete map. No convolution, EMA, adversary or entropy coder.
AWC1 packets use a fixed 8 kHz / four-sample block teaching protocol.
"""
import hashlib
import json
import struct
import numpy as np

HEADER=struct.Struct('!4sHBB4s')


def array(value,shape=None,bound=8):
    a=np.asarray(value)
    if a.dtype.kind not in 'fiu' or not 1<=a.size<=16384 or not np.isfinite(a).all() or np.any((a < -bound)|(a > bound)) or (shape is not None and a.shape!=shape):raise ValueError('Invalid bounded real array')
    return a.astype(float)


def parameters(value):
    if not isinstance(value,dict) or set(value)!={'encoder','decoder','books'}:raise ValueError('Invalid model fields')
    p={k:array(value[k],shape) for k,shape in [('encoder',(4,2)),('decoder',(2,4)),('books',(2,4,2))]}
    if np.any(p['books'][:,0]!=0):raise ValueError('Code zero is fixed at the zero vector')
    return p


def blocks(signal):
    x=array(signal,bound=1)
    if x.ndim!=1 or not 1<=len(x)<=1024:raise ValueError('Use 1 to 1024 normalized samples')
    return np.pad(x,(0,(-len(x))%4)).reshape(-1,4)


def quantize(latent,books,active=2):
    z=array(latent,bound=64);b=array(books,(2,4,2))
    if z.ndim!=2 or z.shape[1]!=2 or not 1<=len(z)<=256 or np.any(b[:,0]!=0) or type(active) is not int or active not in (1,2):raise ValueError('Invalid residual quantizer input')
    residual=z.copy();total=np.zeros_like(z);codes=[];errors=[float(np.mean(residual**2))]
    for layer in range(active):
        distance=np.sum((residual[:,None,:]-b[layer])**2,axis=2);index=distance.argmin(axis=1)
        q=b[layer,index];codes.append(index);total+=q;residual-=q;errors.append(float(np.mean(residual**2)))
    return dict(values=total,codes=np.stack(codes,axis=1),residual_mse=errors)


def initialize(seed=7):
    if type(seed) is not int or not 0<=seed<2**32:raise ValueError('Invalid seed')
    rng=np.random.default_rng(seed);books=rng.normal(0,.3,(2,4,2));books[:,0]=0
    return dict(encoder=rng.normal(0,.4,(4,2)),decoder=rng.normal(0,.4,(2,4)),books=books)


def objective(signal,value,active=2,beta=.25):
    x=blocks(signal);p=parameters(value)
    if type(beta) not in (int,float) or not 0<=beta<=1:raise ValueError('Invalid commitment weight')
    z=x@p['encoder'];q=quantize(z,p['books'],active);reconstruction=q['values']@p['decoder'];residual=reconstruction-x
    reconstruction_loss=float(np.mean(residual**2));commitment=float(np.mean((z-q['values'])**2))
    dy=2*residual/x.size;decoder_gradient=q['values'].T@dy
    dz=dy@p['decoder'].T+2*beta*(z-q['values'])/z.size
    return dict(loss=reconstruction_loss+beta*commitment,reconstruction_loss=reconstruction_loss,commitment=commitment,latent=z,quantized=q['values'],codes=q['codes'],residual_mse=q['residual_mse'],signal=reconstruction.ravel()[:len(signal)],gradient=dict(encoder=x.T@dz,decoder=decoder_gradient))


def update_books(latent,books):
    z=array(latent,bound=64);b=array(books,(2,4,2)).copy()
    if z.ndim!=2 or z.shape[1]!=2 or not 1<=len(z)<=256 or np.any(b[:,0]!=0):raise ValueError('Invalid codebook update')
    residual=z.copy()
    for layer in range(2):
        selected=np.sum((residual[:,None,:]-b[layer])**2,axis=2).argmin(axis=1)
        for index in range(1,4):
            members=residual[selected==index]
            if len(members):b[layer,index]=np.clip(members.mean(axis=0),-8,8)
        selected=np.sum((residual[:,None,:]-b[layer])**2,axis=2).argmin(axis=1)
        residual-=b[layer,selected]
    return b


def fit(signal,steps=250,rate=.05):
    if type(steps) is not int or not 0<=steps<=500 or type(rate) not in (int,float) or not 0<rate<=.1:raise ValueError('Invalid training settings')
    x=blocks(signal);p=initialize();history=[]
    for _ in range(steps):
        r=objective(signal,p);history.append(r['reconstruction_loss'])
        for key in ['encoder','decoder']:p[key]-=rate*r['gradient'][key]
        p['books']=update_books(x@p['encoder'],p['books'])
    history.append(objective(signal,p)['reconstruction_loss'])
    return dict(parameters=p,history=history)


def model_tag(value):
    p=parameters(value)
    return hashlib.sha256(p['decoder'].astype('>f8').tobytes()+p['books'].astype('>f8').tobytes()).digest()[:4]


def pack(codes,length,tag):
    c=np.asarray(codes)
    if type(length) is not int or not 1<=length<=1024 or type(tag) is not bytes or len(tag)!=4 or c.dtype.kind not in 'iu' or c.ndim!=2 or c.shape[0]!=(length+3)//4 or c.shape[1] not in (1,2) or np.any((c<0)|(c>3)):raise ValueError('Invalid packet inputs')
    word=0
    for index in c.ravel():word=(word<<2)|int(index)
    payload_bits=c.size*2;byte_count=(payload_bits+7)//8;padding=byte_count*8-payload_bits
    return HEADER.pack(b'AWC1',length,c.shape[1],2,tag)+(word<<padding).to_bytes(byte_count,'big')


def unpack(packet,expected_tag):
    if type(packet) is not bytes or type(expected_tag) is not bytes or len(expected_tag)!=4 or not HEADER.size<=len(packet)<=140:raise ValueError('Invalid packet size/type')
    magic,length,active,bits,tag=HEADER.unpack(packet[:HEADER.size])
    if magic!=b'AWC1' or not 1<=length<=1024 or active not in (1,2) or bits!=2 or tag!=expected_tag:raise ValueError('Unsupported format or decoder model mismatch')
    count=((length+3)//4)*active;payload_bits=count*bits;byte_count=(payload_bits+7)//8;padding=byte_count*8-payload_bits
    if len(packet)!=HEADER.size+byte_count:raise ValueError('Truncated or extra payload')
    word=int.from_bytes(packet[HEADER.size:],'big')
    if word&((1<<padding)-1):raise ValueError('Nonzero padding bits')
    word>>=padding;codes=np.array([(word>>(2*(count-1-i)))&3 for i in range(count)]).reshape(-1,active)
    return dict(length=length,codes=codes,payload_bits=payload_bits,header_bytes=HEADER.size,padding_bits=padding)


def encode(signal,value,active=2):
    p=parameters(value);x=blocks(signal);q=quantize(x@p['encoder'],p['books'],active)
    return pack(q['codes'],len(signal),model_tag(p))


def decode(packet,value):
    p=parameters(value);info=unpack(packet,model_tag(p));codes=info['codes'];latent=np.zeros((len(codes),2))
    for layer in range(codes.shape[1]):latent+=p['books'][layer,codes[:,layer]]
    return (latent@p['decoder']).ravel()[:info['length']]


def demo():
    x=.65*np.sin(2*np.pi*np.arange(128)/16)+.15*np.sin(2*np.pi*np.arange(128)/7);trained=fit(x);p=trained['parameters'];rates={}
    for active in (1,2):
        packet=encode(x,p,active);restored=decode(packet,p);info=unpack(packet,model_tag(p))
        rates[str(active)]=dict(active=active,nominal_bps=8000/4*active*2,payload_bits=info['payload_bits'],packet_bytes=len(packet),packet_bps=len(packet)*8/(len(x)/8000),mse=float(np.mean((restored-x)**2)),packet_hex=packet.hex(),codes=info['codes'].tolist(),waveform=restored.tolist())
    z=np.array([[1.,.1]]);b=np.array([[[0,0],[0,.1],[0,0],[0,0]],[[0,0],[.8,.5],[0,0],[0,0]]],float);a=quantize(z,b,1);c=quantize(z,b,2);scale=np.diag([1.,10.])
    return dict(protocol=dict(sample_rate=8000,block_size=4,latent_width=2,codebook_size=4,header_bytes=HEADER.size,model_bytes=(p['decoder'].size+p['books'].size)*8,model_out_of_band=True),training=dict(first=trained['history'][0],last=trained['history'][-1],history=trained['history'][::10]),rates=rates,original=x.tolist(),parameters={k:v.tolist() for k,v in p.items()},
        latent_vs_decoded=dict(latent_mse=[a['residual_mse'][-1],c['residual_mse'][-1]],decoded_mse=[float(np.mean(((z-a['values'])@scale)**2)),float(np.mean(((z-c['values'])@scale)**2))]))


if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
