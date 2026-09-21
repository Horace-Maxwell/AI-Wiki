import json,math,re
from collections import Counter,defaultdict

DOCUMENTS=(
 'repair bicycle brake cable',
 'bicycle brake adjustment guide',
 'bicycle paint blue frame',
 'car brake cable repair',
 'cycle stopping wire replacement',
 'repair bicycle brake cable cable cable',
 '',
 'brake cable bicycle repair',
 'cell cycle stopping research',
)

def tokens(text):
    if not isinstance(text,str) or len(text)>2000:raise ValueError('text of at most2000 characters required')
    return re.findall(r'[a-z]+',text.lower())

def corpus(documents):
    if not isinstance(documents,(list,tuple)) or not 1<=len(documents)<=100:raise ValueError('one to100 documents required')
    return [tokens(d) for d in documents]


def build(documents=DOCUMENTS):
    index={}
    for doc,ts in enumerate(corpus(documents)):
        for t in set(ts):index.setdefault(t,set()).add(doc)
    return index

def parse(query):
    if not isinstance(query,str) or not 1<=len(query)<=200:raise ValueError('nonempty bounded query required')
    matches=list(re.finditer(r'[A-Za-z]+|[()]',query));last=0;ts=[]
    for m in matches:
        if query[last:m.start()].strip():raise ValueError('unsupported character')
        ts.append(m.group());last=m.end()
    if query[last:].strip() or not ts or len(ts)>64:raise ValueError('invalid or oversized query')
    pos=0
    def unary(depth):
        nonlocal pos
        if depth>16 or pos>=len(ts):raise ValueError('missing operand or excessive nesting')
        word=ts[pos];pos+=1
        if word=='NOT':return ('not',unary(depth+1))
        if word=='(':
            result=disjunction(depth+1)
            if pos>=len(ts) or ts[pos]!=')':raise ValueError('unmatched parenthesis')
            pos+=1;return result
        if word in ['AND','OR',')']:raise ValueError('operand required')
        return ('term',word.lower())
    def conjunction(depth):
        nonlocal pos
        node=unary(depth)
        while pos<len(ts) and ts[pos]=='AND':pos+=1;node=('and',node,unary(depth))
        return node
    def disjunction(depth):
        nonlocal pos
        node=conjunction(depth)
        while pos<len(ts) and ts[pos]=='OR':pos+=1;node=('or',node,conjunction(depth))
        return node
    tree=disjunction(0)
    if pos!=len(ts):raise ValueError('explicit operator required')
    return tree

def evaluate(tree,index,live):
    op=tree[0]
    if op=='term':return set(index.get(tree[1],set()))&set(live)
    if op=='not':return set(live)-evaluate(tree[1],index,live)
    a=evaluate(tree[1],index,live);b=evaluate(tree[2],index,live)
    if op=='and':return a&b
    if op=='or':return a|b
    raise ValueError('unknown operator')

def intersect(a,b):
    i=j=comparisons=0;out=[]
    while i<len(a) and j<len(b):
        comparisons+=1
        if a[i]==b[j]:out.append(a[i]);i+=1;j+=1
        elif a[i]<b[j]:i+=1
        else:j+=1
    return out,comparisons

def plan(terms,index,ascending):
    if not terms:raise ValueError('terms required')
    order=sorted(terms,key=lambda t:len(index.get(t,set())),reverse=not ascending);result=sorted(index.get(order[0],set()));count=0;sizes=[len(result)]
    for t in order[1:]:
        if not result:break
        result,n=intersect(result,sorted(index.get(t,set())));count+=n;sizes.append(len(result))
    return dict(order=order,result=result,comparisons=count,intermediate_sizes=sizes)

def demo():
    index=build();live=set(range(len(DOCUMENTS)))
    queries=['bicycle AND brake AND NOT paint','bicycle OR brake AND cable','(bicycle OR brake) AND cable','NOT bicycle','NOT quasar','NOT (bicycle OR car)','NOT bicycle AND NOT car']
    result={q:sorted(evaluate(parse(q),index,live)) for q in queries}
    terms=['bicycle','brake','adjustment']
    return dict(documents=list(DOCUMENTS),results=result,without_doc7=sorted(evaluate(parse('bicycle AND brake'),index,live-{7})),plans={'shortest_first':plan(terms,index,True),'longest_first':plan(terms,index,False)},empty_document_id=6,scope='Small explicit Boolean grammar: NOT before AND before OR, uppercase operators, complement over declared live IDs; not Lucene query syntax.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
