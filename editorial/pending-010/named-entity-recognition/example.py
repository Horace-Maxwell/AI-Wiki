"""Original tiny linear-chain CRF and strict span evaluation for NER.

Default BIO2 constraints apply to both training and decoding. The cited neural
paper used IOBES and sums over all sequences; bio2=False demonstrates the
unrestricted normalization, while this toy keeps a BIO2 label inventory.
No LSTM, character encoder, external data or pretrained weights are used here.
"""
import json,math
import numpy as np
TAGS=('O','B-PER','I-PER','B-ORG','I-ORG')
UNK='<UNK>'


def text_token(value):
    if not isinstance(value,str) or not value or value==UNK or any(c.isspace() or 0xD800<=ord(c)<=0xDFFF for c in value):raise ValueError('One nonempty token without reserved UNK required')
    return value


def tag_parts(tag):
    if tag=='O':return 'O',None
    if not isinstance(tag,str) or len(tag)<3 or tag[0] not in 'BI' or tag[1]!='-' or not tag[2:] or any(c.isspace() for c in tag):raise ValueError('O, B-type or I-type required')
    return tag[0],tag[2:]


def bio2_masks(tags):
    parts=[tag_parts(t) for t in tags]
    if 'O' not in tags or len(set(tags))!=len(tags):raise ValueError('Unique BIO2 tags including O required')
    start=np.array([prefix!='I' for prefix,_ in parts])
    edge=np.array([[q!='I' or (p in ('B','I') and a==b) for q,b in parts] for p,a in parts])
    return start,edge


def iob1_to_bio2(tags):
    if not isinstance(tags,(list,tuple)):raise ValueError('Tag sequence required')
    result=[];previous_type=None
    for tag in tags:
        prefix,entity=tag_parts(tag)
        result.append('B-'+entity if prefix=='I' and entity!=previous_type else tag)
        previous_type=entity
    return result


def spans(tags,scheme='BIO2'):
    if scheme not in ('BIO2','IOB1') or not isinstance(tags,(list,tuple)):raise ValueError('Declared IOB1 or BIO2 sequence required')
    values=iob1_to_bio2(tags) if scheme=='IOB1' else list(tags);found=[];start=None;entity=None
    for i,tag in enumerate(values+['O']):
        prefix,kind=tag_parts(tag)
        if prefix=='I' and (start is None or kind!=entity):raise ValueError('Invalid BIO2 continuation')
        if prefix in ('O','B'):
            if start is not None:found.append((start,i,entity))
            start=i if prefix=='B' else None;entity=kind
    return found


def span_metrics(gold,predicted,scheme='BIO2'):
    if not isinstance(gold,(list,tuple)) or not isinstance(predicted,(list,tuple)) or len(gold)!=len(predicted):raise ValueError('Aligned sentences required')
    true=set();guess=set();correct=total=0
    for i,(g,p) in enumerate(zip(gold,predicted)):
        if len(g)!=len(p):raise ValueError('Aligned tokens required')
        true.update((i,*s) for s in spans(g,scheme));guess.update((i,*s) for s in spans(p,scheme))
        correct+=sum(a==b for a,b in zip(g,p));total+=len(g)
    tp=len(true&guess);fp=len(guess-true);fn=len(true-guess);denominator=2*tp+fp+fn
    return {'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,
            'f1':2*tp/denominator if denominator else None,'token_accuracy':correct/total if total else None,'tokens':total}


def initialize(sentences,seed=29):
    if type(seed) is not int or seed<0 or not isinstance(sentences,(list,tuple)) or not sentences:raise ValueError('Sentences and nonnegative seed required')
    words=set()
    for row in sentences:
        if not isinstance(row,(list,tuple)):raise ValueError('Pretokenized sentence required')
        words.update(text_token(w) for w in row)
    if not words:raise ValueError('At least one token required')
    vocabulary=[UNK]+sorted(words);k=len(TAGS);rng=np.random.default_rng(seed)
    return {'tags':list(TAGS),'vocabulary':vocabulary,'emission':rng.normal(0,.03,(len(vocabulary),k)),
            'transition':rng.normal(0,.03,(k,k)),'start':np.zeros(k),'end':np.zeros(k)}


def checked(model,words,bio2):
    if type(bio2) is not bool or not isinstance(words,(list,tuple)):raise ValueError('Boolean constraint policy and token sequence required')
    words=[text_token(w) for w in words];tags=model['tags'];vocabulary=model['vocabulary'];k=len(tags)
    start_mask,edge_mask=bio2_masks(tags)
    if not vocabulary or vocabulary[0]!=UNK or len(set(vocabulary))!=len(vocabulary):raise ValueError('Unique vocabulary with leading UNK required')
    p={key:np.asarray(model[key],dtype=float) for key in ('emission','transition','start','end')}
    for key,shape in [('emission',(len(vocabulary),k)),('transition',(k,k)),('start',(k,)),('end',(k,))]:
        if p[key].shape!=shape or not np.isfinite(p[key]).all():raise ValueError('Finite parameter tables with matching shapes required')
    index={w:i for i,w in enumerate(vocabulary)};ids=[index.get(w,0) for w in words]
    start=np.where(start_mask,p['start'],-np.inf) if bio2 else p['start']
    edge=np.where(edge_mask,p['transition'],-np.inf) if bio2 else p['transition']
    return p,ids,start,edge


def logsumexp(values):
    values=np.asarray(values,dtype=float)
    if np.isnan(values).any() or np.isposinf(values).any():raise ValueError('Invalid log scores')
    maximum=float(np.max(values))
    return -math.inf if maximum==-math.inf else maximum+math.log(float(np.exp(values-maximum).sum()))


def infer(model,words,bio2=True):
    p,ids,start,edge=checked(model,words,bio2);n=len(ids);k=len(model['tags'])
    if not n:return {'log_partition':0.,'centered_log_partition':0.,'score_offset':0.,'best_score':0.,'tags':[],'node':np.empty((0,k)),'edge':np.empty((0,k,k))}
    unary=p['emission'][ids];forward=np.empty((n,k));best=np.empty((n,k));back=np.zeros((n,k),dtype=int)
    # Remove path-independent constants before dynamic programming.
    umax=unary.max(axis=1);smax=float(start.max());emax=float(edge.max());endmax=float(p['end'].max())
    try:offset=math.fsum([*umax,smax,(n-1)*emax,endmax])
    except OverflowError as error:raise ValueError('Absolute sequence score cannot be represented') from error
    if not math.isfinite(offset):raise ValueError('Absolute sequence score cannot be represented')
    unary=unary-umax[:,None];start=start-smax;edge=edge-emax;end=p['end']-endmax
    try:
        with np.errstate(over='raise',invalid='raise'):
            forward[0]=best[0]=start+unary[0]
            for i in range(1,n):
                for j in range(k):
                    forward[i,j]=logsumexp(forward[i-1]+edge[:,j])+unary[i,j]
                    values=best[i-1]+edge[:,j];back[i,j]=int(np.argmax(values));best[i,j]=values[back[i,j]]+unary[i,j]
            z=logsumexp(forward[-1]+end);last=int(np.argmax(best[-1]+end));value=float(best[-1,last]+end[last])
            path=[last]
            for i in range(n-1,0,-1):path.append(int(back[i,path[-1]]))
            path.reverse();backward=np.empty((n,k));backward[-1]=end
            for i in range(n-2,-1,-1):
                for j in range(k):backward[i,j]=logsumexp(edge[j]+unary[i+1]+backward[i+1])
            node=np.exp(forward+backward-z);edges=np.empty((n-1,k,k))
            for i in range(n-1):edges[i]=np.exp(forward[i,:,None]+edge+unary[i+1,None,:]+backward[i+1,None,:]-z)
    except FloatingPointError as error:raise ValueError('CRF arithmetic exceeds the floating-point range') from error
    return {'log_partition':z+offset,'centered_log_partition':z,'score_offset':offset,'best_score':value+offset,'tags':[model['tags'][j] for j in path],'node':node,'edge':edges}


def score(model,words,labels,bio2=True):
    p,ids,start,edge=checked(model,words,bio2);lookup={t:i for i,t in enumerate(model['tags'])}
    if not isinstance(labels,(list,tuple)) or len(labels)!=len(ids) or any(t not in lookup for t in labels):raise ValueError('One known label per token required')
    if not ids:return 0.
    y=[lookup[t] for t in labels]
    value=start[y[0]]+p['end'][y[-1]]+sum(p['emission'][w,t] for w,t in zip(ids,y))+sum(edge[a,b] for a,b in zip(y,y[1:]))
    if np.isnan(value) or np.isposinf(value):raise ValueError('CRF score overflow')
    return float(value)


def loss_gradient(model,words,labels,bio2=True):
    p,ids,_,_=checked(model,words,bio2);gold=score(model,words,labels,bio2)
    if not math.isfinite(gold):raise ValueError('Gold sequence is excluded by the constraint policy')
    r=infer(model,words,bio2);gradient={key:np.zeros_like(value) for key,value in p.items()}
    if ids:
        y=[model['tags'].index(t) for t in labels];d=r['node'].copy();d[np.arange(len(y)),y]-=1;np.add.at(gradient['emission'],ids,d)
        gradient['transition']=r['edge'].sum(axis=0)
        for a,b in zip(y,y[1:]):gradient['transition'][a,b]-=1
        gradient['start']=r['node'][0].copy();gradient['start'][y[0]]-=1
        gradient['end']=r['node'][-1].copy();gradient['end'][y[-1]]-=1
    centered_gold=0.
    if ids:
        _,_,start,edge=checked(model,words,bio2)
        centered_gold=float(start[y[0]]-start.max())+float(p['end'][y[-1]]-p['end'].max())
        centered_gold+=sum(float(p['emission'][w,t]-p['emission'][w].max()) for w,t in zip(ids,y))
        centered_gold+=sum(float(edge[a,b]-edge.max()) for a,b in zip(y,y[1:]))
    return r['centered_log_partition']-centered_gold,gradient,r


def train(initial,sentences,labels,steps=60,rate=.5,bio2=True):
    if not isinstance(sentences,(list,tuple)) or not sentences or len(sentences)!=len(labels):raise ValueError('Aligned nonempty training collection required')
    if type(steps) is not int or steps<0 or isinstance(rate,bool) or not isinstance(rate,(int,float)) or not math.isfinite(rate) or rate<=0:raise ValueError('Nonnegative steps and positive finite rate required')
    keys=('emission','transition','start','end');model={key:(np.array(v,copy=True,dtype=float) if key in keys else list(v)) for key,v in initial.items()}
    def batch(current):
        total=0.;g={key:np.zeros_like(current[key]) for key in keys}
        for words,tags in zip(sentences,labels):
            value,part,_=loss_gradient(current,words,tags,bio2);total+=value
            for key in keys:g[key]+=part[key]
        return total/len(sentences),{key:value/len(sentences) for key,value in g.items()}
    value,g=batch(model);trace=[value]
    for _ in range(steps):
        norm=sum(float(np.sum(v*v)) for v in g.values())
        if norm<1e-24:break
        step=rate
        for _ in range(40):
            candidate=dict(model)
            for key in keys:candidate[key]=model[key]-step*g[key]
            try:new,ng=batch(candidate)
            except (ValueError,FloatingPointError):new=math.inf
            if new<=value-1e-4*step*norm:break
            step*=.5
        else:raise ValueError('No decreasing step found')
        model,value,g=candidate,new,ng;trace.append(value)
    return model,trace


def demo():
    sentences=[['Ada','joins','Acme','Labs'],['Bo','visits','Acme'],['Acme','hires','Ada'],['Ada','visits','Bo']]
    labels=[['B-PER','O','B-ORG','I-ORG'],['B-PER','O','B-ORG'],['B-ORG','O','B-PER'],['B-PER','O','B-PER']]
    initial=initialize(sentences);model,trace=train(initial,sentences,labels)
    queries=sentences+[['Mira','joins','Acme','Labs']];results=[]
    for words in queries:
        r=infer(model,words);results.append({'tokens':words,'tags':r['tags'],'spans':spans(r['tags']),'log_partition':r['log_partition'],'best_score':r['best_score'],'node':r['node'].tolist()})
    hand=initialize([['x','y']])
    for key in ('emission','transition','start','end'):hand[key][:]=0
    zero={str(policy):{'loss':loss_gradient(hand,['x','y'],['B-PER','I-PER'],policy)[0],
                       'node':infer(hand,['x','y'],policy)['node'].tolist()} for policy in [True,False]}
    hand['emission'][hand['vocabulary'].index('x'),2]=3.
    invalid={'unrestricted':infer(hand,['x'],False)['tags'],'constrained':infer(hand,['x'],True)['tags']}
    gold=[['B-PER','O','B-ORG','I-ORG']];pred=[['B-PER','O','B-ORG','O']]
    return {'training':sentences,'gold':labels,'loss_trace':trace,'queries':results,'zero_score_models':zero,'invalid_local_preference':invalid,
            'iob1':['I-ORG','I-ORG','O','I-PER','B-PER'],'converted_bio2':iob1_to_bio2(['I-ORG','I-ORG','O','I-PER','B-PER']),
            'span_boundary_error':span_metrics(gold,pred),'outside_inflation':span_metrics([gold[0]+['O']*20],[pred[0]+['O']*20]),
            'empty_entity_case':span_metrics([['O']],[['O']]),
            'scope':'Original lexical CRF with optional hard BIO2 constraints, exact forward-backward and Viterbi. No LSTM or CoNLL reproduction. Original CoNLL IOB1, BIO2 and paper unrestricted sequence normalization are distinguished; span metrics require exact type and boundaries.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
