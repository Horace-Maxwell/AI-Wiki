"""Original two-layer bidirectional tanh LM and frozen layer mixing.

ELMo motivates the distinction between static and contextual representations.
This toy uses lookup inputs, tanh cells and fixed sequence length, not ELMo's
character CNN, projected LSTMs, large pretraining corpus or semantic benchmark.
"""
import itertools,json,math
import numpy as np
DIRECTIONS=('forward','backward')
PARAMETERS=('embedding','output','output_bias')+tuple(f'{direction}_{part}{layer}' for direction in DIRECTIONS for layer in (0,1) for part in ('x','h','b'))
UNK='<UNK>'


def word(value):
    if not isinstance(value,str) or not value or value==UNK or any(c.isspace() or 0xD800<=ord(c)<=0xDFFF for c in value):raise ValueError('Pretokenized nonempty words without reserved UNK required')
    return value


def initialize(sentences,dim=3,seed=31):
    if type(dim) is not int or dim<1 or type(seed) is not int or seed<0:raise ValueError('Positive dimension and nonnegative seed required')
    if not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Training sentences required')
    tokens=set()
    for row in sentences:
        if not isinstance(row,(list,tuple)):raise ValueError('Pretokenized sentences required')
        tokens.update(word(w) for w in row)
    if not tokens:raise ValueError('At least one training token required')
    vocabulary=[UNK]+sorted(tokens);v=len(vocabulary);rng=np.random.default_rng(seed)
    model={'vocabulary':vocabulary,'embedding':rng.normal(0,.15,(v,dim)),'output':rng.normal(0,.15,(v,dim)),'output_bias':np.zeros(v)}
    for direction in DIRECTIONS:
        for layer in (0,1):
            for part in ('x','h'):model[f'{direction}_{part}{layer}']=rng.normal(0,.15,(dim,dim))
            model[f'{direction}_b{layer}']=np.zeros(dim)
    return model


def checked(model,words):
    if not isinstance(words,(list,tuple)):raise ValueError('Pretokenized sentence required')
    words=[word(w) for w in words];vocab=model['vocabulary'];p={k:np.asarray(model[k],dtype=float) for k in PARAMETERS}
    if not vocab or vocab[0]!=UNK or len(set(vocab))!=len(vocab) or p['embedding'].ndim!=2 or not all(p['embedding'].shape):raise ValueError('Vocabulary and embedding table required')
    v,d=p['embedding'].shape
    if len(vocab)!=v:raise ValueError('Vocabulary dimension mismatch')
    for key,value in p.items():
        expected=(v,d) if key in ('embedding','output') else (v,) if key=='output_bias' else (d,) if '_b' in key else (d,d)
        if value.shape!=expected or not np.isfinite(value).all():raise ValueError('Finite matching parameter arrays required')
    index={w:i for i,w in enumerate(vocab)};return p,[index.get(w,0) for w in words]


def softmax(values):
    a=np.asarray(values,dtype=float)
    if a.ndim!=1 or not len(a) or not np.isfinite(a).all():raise ValueError('Finite score vector required')
    shifted=a-a.max();weights=np.exp(shifted);return weights/weights.sum(),float(a.max()+math.log(float(weights.sum())))


def states(p,ids,direction):
    d=p['embedding'].shape[1];h=[np.zeros((len(ids)+1,d)),np.zeros((len(ids)+1,d))]
    try:
        with np.errstate(over='raise',invalid='raise'):
            for t,index in enumerate(ids):
                x=p['embedding'][index]
                for layer in (0,1):
                    h[layer][t+1]=np.tanh(p[f'{direction}_x{layer}']@x+p[f'{direction}_h{layer}']@h[layer][t]+p[f'{direction}_b{layer}']);x=h[layer][t+1]
    except FloatingPointError as error:raise ValueError('Recurrent state arithmetic overflow') from error
    return h


def centered_output(p):
    # A common output row and a common bias do not affect softmax probabilities.
    try:
        with np.errstate(over='raise',invalid='raise'):
            return p['output']-p['output'][0],p['output_bias']-p['output_bias'].max()
    except FloatingPointError as error:raise ValueError('Output contrast exceeds floating-point range') from error


def direction_loss(p,ids,direction):
    h=states(p,ids,direction);g={k:np.zeros_like(v) for k,v in p.items()};dh=[np.zeros_like(x) for x in h];total=0.;output,bias=centered_output(p)
    for t,index in enumerate(ids):
        logits=output@h[1][t]+bias;prob,_=softmax(logits)
        shifted=logits-logits.max();total+=math.log(float(np.exp(shifted).sum()))-shifted[index]
        delta=prob.copy();delta[index]-=1
        g['output']+=np.outer(delta,h[1][t]);g['output_bias']+=delta;dh[1][t]+=output.T@delta
    for t in range(len(ids)-1,-1,-1):
        for layer in (1,0):
            delta=dh[layer][t+1]*(1-h[layer][t+1]**2);x=p['embedding'][ids[t]] if layer==0 else h[0][t+1]
            xkey=f'{direction}_x{layer}';hkey=f'{direction}_h{layer}';bkey=f'{direction}_b{layer}'
            g[xkey]+=np.outer(delta,x);g[hkey]+=np.outer(delta,h[layer][t]);g[bkey]+=delta;dh[layer][t]+=p[hkey].T@delta
            if layer:dh[0][t+1]+=p[xkey].T@delta
            else:g['embedding'][ids[t]]+=p[xkey].T@delta
    return float(total),g,h


def loss_gradient(model,words):
    p,ids=checked(model,words)
    try:
        with np.errstate(over='raise',invalid='raise'):
            left,lg,_=direction_loss(p,ids,'forward');right,rg,_=direction_loss(p,ids[::-1],'backward')
            denominator=max(1,2*len(ids));gradient={k:(lg[k]+rg[k])/denominator for k in p}
    except FloatingPointError as error:raise ValueError('LM arithmetic exceeds the floating-point range') from error
    return (left+right)/denominator,gradient,{'forward_log_probability':-left,'backward_log_probability':-right,'targets':2*len(ids)}


def token_probabilities(model,words,direction='forward'):
    if direction not in DIRECTIONS:raise ValueError('Forward or backward required')
    p,ids=checked(model,words);ordered=ids if direction=='forward' else ids[::-1];h=states(p,ordered,direction);output,bias=centered_output(p)
    probabilities=np.array([softmax(output@h[1][i]+bias)[0] for i in range(len(ids))]).reshape(len(ids),len(model['vocabulary']))
    return probabilities if direction=='forward' else probabilities[::-1]


def mix(layers,logits=(0.,0.,0.),gamma=1.):
    layers=np.asarray(layers,dtype=float);scores=np.asarray(logits,dtype=float)
    if layers.ndim!=3 or scores.ndim!=1 or layers.shape[0]!=len(scores) or not layers.shape[0] or not layers.shape[2] or not np.isfinite(layers).all():raise ValueError('Finite layer/token/feature tensor required')
    if isinstance(gamma,bool) or not isinstance(gamma,(int,float)) or not math.isfinite(gamma):raise ValueError('Finite scalar scale required')
    weights,_=softmax(scores)
    try:
        with np.errstate(over='raise',invalid='raise'):
            average=np.tensordot(weights,layers,axes=(0,0));output=gamma*average
    except FloatingPointError as error:raise ValueError('Mixture arithmetic overflow') from error
    if not np.isfinite(output).all():raise ValueError('Nonfinite mixture')
    return output,weights,average


def mix_gradient(layers,upstream,logits=(0.,0.,0.),gamma=1.):
    layers=np.asarray(layers,dtype=float);upstream=np.asarray(upstream,dtype=float);output,weights,average=mix(layers,logits,gamma)
    if upstream.shape!=output.shape or not np.isfinite(upstream).all():raise ValueError('Finite matching output gradient required')
    return {'logits':gamma*weights*np.sum((layers-average[None])*upstream[None],axis=(1,2)),
            'gamma':float(np.sum(average*upstream)),'layers':gamma*weights[:,None,None]*upstream[None]}


def represent(model,words,logits=(0.,0.,0.),gamma=1.):
    p,ids=checked(model,words);left=states(p,ids,'forward');right=states(p,ids[::-1],'backward')
    static=p['embedding'][ids];layers=np.stack([np.concatenate([static,static],axis=1)]+[np.concatenate([left[layer][1:],right[layer][1:][::-1]],axis=1) for layer in (0,1)])
    vector,weights,_=mix(layers,logits,gamma)
    return {'layers':layers,'vectors':vector,'weights':weights,'gamma':gamma}


def train(initial,sentences,steps=80,rate=.8):
    if not isinstance(sentences,(list,tuple)) or not sentences or not sum(len(row) for row in sentences):raise ValueError('Nonempty token corpus required')
    if type(steps) is not int or steps<0 or isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<=0:raise ValueError('Nonnegative steps and positive finite rate required')
    model={k:(np.array(v,dtype=float,copy=True) if k in PARAMETERS else list(v)) for k,v in initial.items()}
    def batch(current):
        total=0.;targets=0;g={k:np.zeros_like(current[k]) for k in PARAMETERS}
        for words in sentences:
            loss,part,info=loss_gradient(current,words);count=info['targets'];total+=count*loss;targets+=count
            for k in g:g[k]+=count*part[k]
        return total/targets,{k:v/targets for k,v in g.items()}
    value,g=batch(model);trace=[value]
    for _ in range(steps):
        norm=sum(float(np.sum(v*v)) for v in g.values())
        if norm<1e-24:break
        step=rate
        for _ in range(40):
            candidate=dict(model)
            for k in PARAMETERS:candidate[k]=model[k]-step*g[k]
            try:new,ng=batch(candidate)
            except (ValueError,FloatingPointError):new=math.inf
            if new<=value-1e-4*step*norm:break
            step*=.5
        else:raise ValueError('No decreasing step found')
        model,value,g=candidate,new,ng;trace.append(value)
    return model,trace


def demo():
    corpus=[['river','bank','floods'],['river','bank','erodes'],['central','bank','lends'],['central','bank','closes'],['the','river','flows'],['the','bank','lends']]
    initial=initialize(corpus);model,trace=train(initial,corpus);queries=[corpus[0],corpus[2]];representations=[]
    for words in queries:
        before=represent(initial,words);after=represent(model,words)
        representations.append({'tokens':words,'before_bank_layers':before['layers'][:,1,:].tolist(),'after_bank_layers':after['layers'][:,1,:].tolist(),
             'mixed_bank_vector':after['vectors'][1].tolist(),'weights':after['weights'].tolist()})
    tiny=initialize([['a','b']],dim=2);mass={'forward':0.,'backward':0.,'product':0.}
    canonical=['unseen','a','b']
    for ids in itertools.product(range(3),repeat=2):
        _,_,info=loss_gradient(tiny,[canonical[i] for i in ids]);f=math.exp(info['forward_log_probability']);b=math.exp(info['backward_log_probability']);mass['forward']+=f;mass['backward']+=b;mass['product']+=f*b
    return {'training':corpus,'vocabulary':model['vocabulary'],'loss_trace':trace,'queries':representations,
            'mapped_length_two_mass':mass,'target_tokens':2*sum(map(len,corpus)),
            'scope':'Original two-layer tanh biLM with separate directional recurrence and shared input/output tables across directions. Fixed-length mapped-vocabulary likelihood, no EOS; token layer duplicated to match concatenated state dimensions. Frozen scalar layer mixing; no character CNN, LSTM, BERT implementation or semantic-quality claim.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
