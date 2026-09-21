"""Metamorphic evaluation of three rule programs on original arithmetic templates."""
import json,re

OPS=('add','subtract','multiply')


def make(op,a,b,name='Rin',extra=None):
    if op not in OPS or any(type(x) is not int or not 1<=x<=20 for x in [a,b]) or (op=='subtract' and b>a):raise ValueError('valid bounded arithmetic instance required')
    if name not in ['Rin','Sol']:raise ValueError('choose an authored fictional name')
    if extra is not None and (type(extra) is not int or not 1<=extra<=20):raise ValueError('bounded shelf label required')
    if op=='add':text=f'{name} has {a} red tiles and {b} blue tiles. How many tiles altogether?';answer=a+b
    elif op=='subtract':text=f'{name} has {a} tiles and gives away {b} tiles. How many remain?';answer=a-b
    else:text=f'{name} packs {a} boxes with {b} tiles each. How many tiles are packed?';answer=a*b
    if extra is not None:text+=f' The shelf label is {extra}.'
    return dict(template=op,text=text,answer=answer)


def grammar_solver(text):
    if not isinstance(text,str) or len(text)>500:raise ValueError('bounded text required')
    patterns=[(r'^(?:Rin|Sol) has (\d+) red tiles and (\d+) blue tiles\.',lambda a,b:a+b),(r'^(?:Rin|Sol) has (\d+) tiles and gives away (\d+) tiles\.',lambda a,b:a-b),(r'^(?:Rin|Sol) packs (\d+) boxes with (\d+) tiles each\.',lambda a,b:a*b)]
    for pattern,fn in patterns:
        match=re.match(pattern,text)
        if match:return fn(*map(int,match.groups()))
    return None


def sweeper(text):
    result=grammar_solver(text)
    if result is None:return None
    values=list(map(int,re.findall(r'\d+',text)))
    return result+sum(values[2:])


def lookup(text):
    if 'red tiles' in text:return 7
    if 'gives away' in text:return 1
    if 'boxes with' in text:return 12
    return None


def evaluate(rows,solver):
    if not rows:raise ValueError('nonempty evaluation rows required')
    outputs=[solver(r['text']) for r in rows];correct=[p==r['answer'] for p,r in zip(outputs,rows)]
    variants=sorted({r['variant'] for r in rows});templates=sorted({r['template'] for r in rows})
    by_variant={v:sum(c for c,r in zip(correct,rows) if r['variant']==v)/sum(r['variant']==v for r in rows) for v in variants}
    all_variants=[all(c for c,r in zip(correct,rows) if r['template']==t) for t in templates]
    return dict(accuracy=sum(correct)/len(rows),coverage=sum(p is not None for p in outputs)/len(rows),by_variant=by_variant,all_variants_per_template=sum(all_variants)/len(templates),outputs=outputs,correct=correct,templates=len(templates),rows=len(rows))


def demo():
    rows=[]
    for op in OPS:
        for variant,args in [('base',dict(a=4,b=3)),('rename',dict(a=4,b=3,name='Sol')),('numbers',dict(a=5,b=2)),('irrelevant',dict(a=4,b=3,extra=7))]:
            rows.append(dict(variant=variant,**make(op,**args)))
    result={name:evaluate(rows,fn) for name,fn in [('grammar',grammar_solver),('memorized',lookup),('sweeper',sweeper)]}
    paired={}
    for a,b in [('grammar','memorized'),('memorized','sweeper')]:
        x=result[a]['correct'];y=result[b]['correct'];paired[a+'_vs_'+b]=dict(first_only=sum(i and not j for i,j in zip(x,y)),second_only=sum(j and not i for i,j in zip(x,y)),both=sum(i and j for i,j in zip(x,y)))
    return dict(rows=rows,results=result,paired=paired,unrecognized=grammar_solver('Rin owns four boxes containing three tiles each.'),scope='Twelve authored variants from three templates; programs are transparent baselines, not language models or independent random test draws.')

if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
