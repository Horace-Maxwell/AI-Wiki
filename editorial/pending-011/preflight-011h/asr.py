"""Finite ASR transcript scoring with explicit tokenization and alignment costs.

Synthetic outputs only: this evaluator neither hears audio nor identifies words.
"""
import json
import unicodedata


def tokens(text,unit='word',normalize=False):
    if not isinstance(text,str) or len(text)>2000 or unit not in ('word','character') or type(normalize) is not bool:raise ValueError('Use bounded text, a named unit and a boolean normalization flag')
    s=unicodedata.normalize('NFC',text)
    if normalize:s=''.join(c for c in s.casefold() if c not in '.,!?，。！？')
    result=s.split() if unit=='word' else [c for c in s if not c.isspace()]
    if len(result)>128:raise ValueError('At most 128 scoring units')
    return result


def align(reference,hypothesis,costs=(1,1,1)):
    if not isinstance(reference,(list,tuple)) or not isinstance(hypothesis,(list,tuple)) or max(len(reference),len(hypothesis))>128 or any(not isinstance(x,str) or not x or len(x)>100 for x in list(reference)+list(hypothesis)):raise ValueError('Use bounded nonempty string tokens')
    if len(costs)!=3 or any(type(x) is not int or not 1<=x<=10 for x in costs):raise ValueError('Positive integer substitution/deletion/insertion costs required')
    sub,delete,insert=costs;n=len(reference);m=len(hypothesis);d=[[0]*(m+1) for _ in range(n+1)];back={}
    for i in range(1,n+1):d[i][0]=i*delete;back[i,0]='D'
    for j in range(1,m+1):d[0][j]=j*insert;back[0,j]='I'
    for i in range(1,n+1):
        for j in range(1,m+1):
            same=reference[i-1]==hypothesis[j-1]
            candidates=[(d[i-1][j-1]+(0 if same else sub),0,'C' if same else 'S'),(d[i-1][j]+delete,1,'D'),(d[i][j-1]+insert,2,'I')]
            value,_,op=min(candidates);d[i][j]=value;back[i,j]=op
    i,j=n,m;path=[];counts={k:0 for k in 'CSDI'}
    while i or j:
        op=back[i,j];counts[op]+=1;path.append(dict(operation=op,reference=reference[i-1] if op!='I' else None,hypothesis=hypothesis[j-1] if op!='D' else None))
        i-=op!='I';j-=op!='D'
    errors=counts['S']+counts['D']+counts['I']
    return dict(reference_length=n,hypothesis_length=m,cost=d[n][m],costs=list(costs),counts=counts,errors=errors,error_rate=errors/n if n else None,path=path[::-1],tie_policy='diagonal, deletion, insertion')


def evaluate(references,hypotheses,unit='word',normalize=False,costs=(1,1,1)):
    if not isinstance(references,(list,tuple)) or not isinstance(hypotheses,(list,tuple)) or not 1<=len(references)<=16 or len(references)!=len(hypotheses):raise ValueError('Use 1–16 paired utterances')
    rows=[align(tokens(r,unit,normalize),tokens(h,unit,normalize),costs) for r,h in zip(references,hypotheses)]
    n=sum(r['reference_length'] for r in rows);errors=sum(r['errors'] for r in rows);defined=[r['error_rate'] for r in rows if r['error_rate'] is not None]
    return dict(unit=unit,normalize=normalize,utterances=rows,errors=errors,reference_units=n,micro_error_rate=errors/n if n else None,macro_error_rate=sum(defined)/len(defined) if defined else None,macro_defined=len(defined),sentence_error_rate=sum(r['errors']>0 for r in rows)/len(rows),empty_reference_insertions=sum(r['errors'] for r in rows if r['reference_length']==0))


def demo():
    refs=['one two three four five six seven eight nine ten','yes'];a=[refs[0],'no'];b=['one two three four five six seven eight X Y','yes']
    return dict(references=refs,A=evaluate(refs,a),B=evaluate(refs,b),above_one=evaluate(['go'],['go now please']),
                empty=evaluate(['','yes'],['invented words','yes']),all_empty=evaluate([''],['invented']),
                normalization=dict(raw=evaluate(['HELLO, world!'],['hello world']),normalized=evaluate(['HELLO, world!'],['hello world'],normalize=True)),
                units=dict(word=evaluate(['中文'],['中 文']),character=evaluate(['中文'],['中 文'],unit='character')),
                cost_policy=dict(unit=align(['a','b'],['b','a']),sclite_weights=align(['a','b'],['b','a'],(4,3,3))),
                semantic_counterexample=evaluate(['do not enter'],['do enter']))


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
