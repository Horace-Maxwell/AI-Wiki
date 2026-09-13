"""Original arc-factored projective parser with an explicit single-root policy.

Input score[head, dependent] includes artificial root0. This is a max-sum
teaching chart, not the original paper's joint tagging/probability models.
"""
import json,math
import numpy as np


def checked_scores(scores,max_tokens):
    if type(max_tokens) is not int or max_tokens<1:raise ValueError('Positive token budget required')
    a=np.asarray(scores,dtype=float)
    if a.ndim!=2 or a.shape[0]!=a.shape[1] or not len(a):raise ValueError('Square scores including root0 required')
    if np.isnan(a).any() or np.isposinf(a).any():raise ValueError('Finite scores or negative infinity required')
    if len(a)-1>max_tokens:raise ValueError('Explicit token budget exceeded; no truncation')
    a=a.copy();a[:,0]=-np.inf;np.fill_diagonal(a,-np.inf);return a


def valid_tree(heads,single_root=True):
    if not isinstance(heads,(list,tuple)) or type(single_root) is not bool:raise ValueError('Parent list and Boolean root policy required')
    n=len(heads)
    if any(type(h) is not int or h<0 or h>n or h==i for i,h in enumerate(heads,1)):return False
    if not n:return True
    if single_root and heads.count(0)!=1:return False
    for node in range(1,n+1):
        seen=set()
        while node:
            if node in seen:return False
            seen.add(node);node=heads[node-1]
    return True


def projective(heads):
    if not valid_tree(heads,single_root=False):return False
    edges=[sorted((h,d)) for d,h in enumerate(heads,1)]
    return not any(a<c<b<d or c<a<d<b for a,b in edges for c,d in edges)


def decode(scores,single_root=True,max_tokens=60):
    if type(single_root) is not bool:raise ValueError('Boolean root policy required')
    a=checked_scores(scores,max_tokens);n=len(a)-1
    if not n:return {'status':'empty','heads':[],'score':0.,'candidates':0,'finite_complete':2,'finite_incomplete':0}
    complete=np.full((n+1,n+1,2),-np.inf);incomplete=complete.copy();back_c={};back_i={};attempts=0
    for i in range(n+1):complete[i,i,:]=0
    try:
        with np.errstate(over='raise',invalid='raise'):
            for width in range(1,n+1):
                for i in range(n+1-width):
                    j=i+width
                    for direction in (0,1):
                        edge=a[j,i] if direction==0 else a[i,j]
                        splits=[0] if single_root and i==0 and direction==1 else range(i,j)
                        for split in splits:
                            attempts+=1;value=complete[i,split,1]+complete[split+1,j,0]+edge
                            if value>incomplete[i,j,direction]:incomplete[i,j,direction]=value;back_i[i,j,direction]=split
                    for split in range(i,j):
                        attempts+=1;value=complete[i,split,0]+incomplete[split,j,0]
                        if value>complete[i,j,0]:complete[i,j,0]=value;back_c[i,j,0]=split
                    for split in range(i+1,j+1):
                        attempts+=1;value=incomplete[i,split,1]+complete[split,j,1]
                        if value>complete[i,j,1]:complete[i,j,1]=value;back_c[i,j,1]=split
    except FloatingPointError as error:raise ValueError('Chart score overflow') from error
    diagnostics={'candidates':attempts,'finite_complete':int(np.isfinite(complete).sum()),'finite_incomplete':int(np.isfinite(incomplete).sum())}
    value=float(complete[0,n,1])
    if not math.isfinite(value):return {'status':'impossible','heads':None,'score':None,**diagnostics}
    heads=[None]*n;stack=[('C',0,n,1)]
    while stack:
        kind,i,j,direction=stack.pop()
        if i==j:continue
        if kind=='I':
            split=back_i[i,j,direction];head,child=(j,i) if direction==0 else (i,j)
            if child==0 or heads[child-1] is not None:raise AssertionError('Invalid recovery')
            heads[child-1]=head;stack.extend([('C',i,split,1),('C',split+1,j,0)])
        else:
            split=back_c[i,j,direction]
            stack.extend([('C',i,split,0),('I',split,j,0)] if direction==0 else [('I',i,split,1),('C',split,j,1)])
    if not valid_tree(heads,single_root) or not projective(heads):raise AssertionError('Recovered invalid tree')
    return {'status':'ok','heads':heads,'score':value,**diagnostics}


def attachment(gold,predicted,gold_labels=None,predicted_labels=None,include=None):
    if len(gold)!=len(predicted) or not valid_tree(gold) or not valid_tree(predicted):raise ValueError('Aligned single-root trees required')
    n=len(gold);mask=[True]*n if include is None else include
    if not isinstance(mask,(list,tuple)) or len(mask)!=n or any(type(x) is not bool for x in mask):raise ValueError('One explicit Boolean per token required')
    labeled=gold_labels is not None or predicted_labels is not None
    if labeled and (not isinstance(gold_labels,(list,tuple)) or not isinstance(predicted_labels,(list,tuple)) or len(gold_labels)!=n or len(predicted_labels)!=n):raise ValueError('Aligned labels required')
    total=sum(mask);correct=sum(use and a==b for use,a,b in zip(mask,gold,predicted))
    joint=sum(use and a==b and x==y for use,a,b,x,y in zip(mask,gold,predicted,gold_labels,predicted_labels)) if labeled else None
    return {'evaluated_tokens':total,'correct_heads':correct,'uas':correct/total if total else None,
            'correct_labeled_arcs':joint,'las':joint/total if labeled and total else None}


def demo():
    # A nonprojective preferred tree: 2->1, root->2, 1->3, 2->4.
    a=np.zeros((5,5))
    for h,d,s in [(2,1,4),(0,2,5),(1,3,8),(2,4,4)]:a[h,d]=s
    preferred=[2,0,1,2];r=decode(a)
    roots=np.zeros((4,4));roots[0,1:]=9
    gold=[2,0,2,2];pred=[2,0,4,2]
    return {'tokens':['w1','w2','w3','w4'],'scores':a.tolist(),'preferred_nonprojective':{'heads':preferred,'valid':valid_tree(preferred),'projective':projective(preferred),'score':21},
            'best_projective':r,'single_root':decode(roots),'multiple_roots':decode(roots,False),
            'attachment_all':attachment(gold,pred,['subj','root','obj','punct'],['subj','root','obj','dep']),
            'attachment_without_last':attachment(gold,pred,['subj','root','obj','punct'],['subj','root','obj','dep'],[True,True,True,False]),
            'scope':'Original fixed arc scores with max-sum projective chart, root0 on the left and explicit one-root-child constraint. Not the original Eisner joint tagging models, a nonprojective MST parser, a UD evaluation script or a corpus benchmark. Diagonal and incoming-root scores are forbidden.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
