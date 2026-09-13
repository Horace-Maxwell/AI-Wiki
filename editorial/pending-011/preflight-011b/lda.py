"""Original bounded collapsed-Gibbs LDA with exact tiny-state verification."""
import itertools, json, math
import numpy as np


def prepare(documents,k,v,alpha=.5,eta=.5):
    if isinstance(k,bool) or not isinstance(k,(int,np.integer)) or not 1<=k<=12:raise ValueError('Use1..12 topics')
    if isinstance(v,bool) or not isinstance(v,(int,np.integer)) or not 1<=v<=128:raise ValueError('Use1..128 vocabulary items')
    if not isinstance(documents,list) or not 1<=len(documents)<=64:raise ValueError('Use1..64 documents')
    d=[];w=[]
    for i,doc in enumerate(documents):
        if not isinstance(doc,list):raise ValueError('Each document is a list of token IDs')
        for word in doc:
            if isinstance(word,bool) or not isinstance(word,(int,np.integer)) or not 0<=word<v:raise ValueError('Token outside fixed vocabulary')
            d.append(i);w.append(int(word))
    if len(w)>2000:raise ValueError('At most2000 tokens in the teaching corpus')
    def prior(value,n):
        a=np.asarray(value,dtype=float)
        if a.ndim==0:a=np.full(n,float(a))
        if a.shape!=(n,) or not np.isfinite(a).all() or (a<1e-6).any() or (a>1e6).any():raise ValueError('Prior entries must lie in[1e-6,1e6]')
        return a
    return np.asarray(d,dtype=int),np.asarray(w,dtype=int),prior(alpha,k),prior(eta,v)


def assignment(value,n,k):
    raw=np.asarray(value)
    if raw.shape!=(n,) or (n and raw.dtype.kind not in 'iu') or (raw<0).any() or (raw>=k).any():raise ValueError('One integer topic ID per token is required')
    return raw.astype(int,copy=True)


def tables(d,w,z,documents,k,v):
    nd=np.zeros((documents,k),dtype=int);nw=np.zeros((k,v),dtype=int)
    np.add.at(nd,(d,z),1);np.add.at(nw,(z,w),1)
    return nd,nw


def local(nd,nw,d,w,a,b,topic_totals=None,prior_total=None):
    totals=nw.sum(1) if topic_totals is None else topic_totals;total=b.sum() if prior_total is None else prior_total
    weights=(nd[d]+a)*(nw[:,w]+b[w])/(totals+total)
    return weights/weights.sum()


def joint_from_counts(nd,nw,a,b):
    result=0.
    for row,prior in [(row,a) for row in nd]+[(row,b) for row in nw]:
        result+=math.lgamma(float(prior.sum()))-math.lgamma(float(row.sum()+prior.sum()))
        result+=sum(math.lgamma(float(n+p))-math.lgamma(float(p)) for n,p in zip(row,prior))
    return result


def log_joint(documents,z,k,v,alpha=.5,eta=.5):
    d,w,a,b=prepare(documents,k,v,alpha,eta);z=assignment(z,len(w),k);nd,nw=tables(d,w,z,len(documents),k,v)
    return joint_from_counts(nd,nw,a,b)


def conditional(documents,z,index,k,v,alpha=.5,eta=.5):
    d,w,a,b=prepare(documents,k,v,alpha,eta);z=assignment(z,len(w),k)
    if isinstance(index,bool) or not isinstance(index,(int,np.integer)) or not 0<=index<len(w):raise ValueError('Invalid token index')
    nd,nw=tables(d,w,z,len(documents),k,v);nd[d[index],z[index]]-=1;nw[z[index],w[index]]-=1
    return local(nd,nw,d[index],w[index],a,b)


def estimates(nd,nw,a,b):
    theta=(nd+a)/(nd.sum(1,keepdims=True)+a.sum());phi=(nw+b)/(nw.sum(1,keepdims=True)+b.sum())
    return theta,phi


def exact(documents,k,v,alpha=.5,eta=.5):
    d,w,a,b=prepare(documents,k,v,alpha,eta)
    if k**len(w)>4096:raise ValueError('Exact enumeration is limited to4096 assignments')
    states=list(itertools.product(range(k),repeat=len(w)));logp=[];predictions=[]
    for z in states:
        nd,nw=tables(d,w,np.asarray(z,dtype=int),len(documents),k,v);logp.append(joint_from_counts(nd,nw,a,b));theta,phi=estimates(nd,nw,a,b);predictions.append(theta@phi)
    logp=np.asarray(logp);peak=float(logp.max());mass=np.exp(logp-peak);evidence=peak+math.log(float(mass.sum()));mass/=mass.sum()
    return {'states':states,'probabilities':mass,'log_evidence':evidence,'posterior_predictive':np.einsum('s,sdv->dv',mass,np.asarray(predictions))}


def sample(documents,k,v,alpha=.5,eta=.5,sweeps=400,burn=50,thin=5,seed=9):
    d,w,a,b=prepare(documents,k,v,alpha,eta)
    for value in (sweeps,burn,thin):
        if isinstance(value,bool) or not isinstance(value,(int,np.integer)):raise ValueError('Sweep controls must be integers')
    if not 1<=sweeps<=2000 or not 0<=burn<sweeps or not 1<=thin<=sweeps-burn or (sweeps-burn)//thin>256 or len(w)*sweeps>5000000:raise ValueError('Invalid or excessive sweep schedule')
    rng=np.random.default_rng(seed);z=rng.integers(k,size=len(w));nd,nw=tables(d,w,z,len(documents),k,v);trace=[joint_from_counts(nd,nw,a,b)];retained=[];prediction=np.zeros((len(documents),v));nk=nw.sum(1);B=b.sum()
    for sweep in range(1,sweeps+1):
        for i in range(len(w)):
            old=z[i];nd[d[i],old]-=1;nw[old,w[i]]-=1;nk[old]-=1
            z[i]=rng.choice(k,p=local(nd,nw,d[i],w[i],a,b,nk,B));nd[d[i],z[i]]+=1;nw[z[i],w[i]]+=1;nk[z[i]]+=1
        trace.append(joint_from_counts(nd,nw,a,b))
        if sweep>burn and (sweep-burn)%thin==0:
            retained.append(z.copy());theta,phi=estimates(nd,nw,a,b);prediction+=theta@phi
    theta,phi=estimates(nd,nw,a,b)
    return {'last_assignment':z,'document_counts':nd,'word_counts':nw,'theta_last':theta,'phi_last':phi,'retained':np.asarray(retained),'posterior_predictive':prediction/len(retained),'log_joint_trace':trace,'kept':len(retained)}


def clean(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {key:clean(item) for key,item in value.items()}
    if isinstance(value,(tuple,list)):return [clean(item) for item in value]
    return value


def demo():
    vocabulary=['apple','pear','orbit','rocket'];documents=[[0,0,1],[2,2,3],[0,2]];fit=sample(documents,2,4,eta=.25);truth=exact(documents,2,4,eta=.25)
    theta=np.array([[.9,.1]]);phi=np.array([[.9,.1],[.1,.9]]);permuted_theta=theta[:,::-1];permuted_phi=phi[::-1]
    return clean({'vocabulary':vocabulary,'documents':documents,'sample':fit,'exact':{'states':len(truth['states']),'log_evidence':truth['log_evidence'],'posterior_predictive':truth['posterior_predictive']},'max_predictive_error':float(np.max(np.abs(fit['posterior_predictive']-truth['posterior_predictive']))),'hand_conditional':conditional([[0,0,1],[1]],[0,0,1,1],0,2,2),'label_switching':{'mean_of_predictions':(theta@phi+permuted_theta@permuted_phi)/2,'product_of_mean_parameters':((theta+permuted_theta)/2)@((phi+permuted_phi)/2)},'scope':'Invented fixed-vocabulary corpus and bounded symmetric-prior collapsed Gibbs. Exact enumeration verifies this tiny example only; a fixed run, training trace or thinning interval does not certify mixing or real topic semantics.'})
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
