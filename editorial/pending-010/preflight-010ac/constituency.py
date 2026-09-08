"""Original CNF PCFG example: Viterbi tree, inside mass and positive parse count.

Local rule normalization does not certify almost-sure finite derivation.
No unary/epsilon rules, grammar conversion, lexical backoff or treebank data.
"""
from collections import Counter
import json,math


def symbol(value):
    if not isinstance(value,str) or not value or any(c.isspace() or 0xD800<=ord(c)<=0xDFFF for c in value):raise ValueError('Nonempty grammar symbol without whitespace required')
    return value


def grammar(rules,start='S'):
    symbol(start)
    if not isinstance(rules,(list,tuple)) or not rules:raise ValueError('Rule collection required')
    rows=[];seen=set();totals=Counter()
    for rule in rules:
        if not isinstance(rule,(list,tuple)) or len(rule)!=3:raise ValueError('Rule is lhs, rhs, probability')
        lhs,rhs,p=rule;symbol(lhs)
        if not isinstance(rhs,(list,tuple)) or len(rhs) not in (1,2):raise ValueError('Only CNF binary or terminal rules supported')
        rhs=tuple(symbol(x) for x in rhs)
        if isinstance(p,bool) or not isinstance(p,(int,float)) or not math.isfinite(p) or not 0<=p<=1:raise ValueError('Probability in [0,1] required')
        if (lhs,rhs) in seen:raise ValueError('Duplicate rule; combine counts before estimating')
        rows.append((lhs,rhs,float(p)));seen.add((lhs,rhs));totals[lhs]+=p
    nonterminals=set(totals)
    if start not in nonterminals or any(not math.isclose(v,1,rel_tol=0,abs_tol=1e-12) for v in totals.values()):raise ValueError('Start symbol and locally normalized rules required')
    for _,rhs,_ in rows:
        if len(rhs)==1 and rhs[0] in nonterminals:raise ValueError('Unary nonterminal rule is not CNF')
        if len(rhs)==2 and any(x not in nonterminals for x in rhs):raise ValueError('Binary children must be nonterminals')
    return {'start':start,'rules':rows,'nonterminals':sorted(nonterminals)}


def estimate(trees,start='S'):
    if not isinstance(trees,(list,tuple)) or not trees:raise ValueError('Annotated trees required')
    counts=Counter();totals=Counter()
    def visit(tree):
        if not isinstance(tree,(list,tuple)) or len(tree) not in (2,3):raise ValueError('CNF tree node required')
        lhs=symbol(tree[0])
        if len(tree)==2:rhs=(symbol(tree[1]),)
        else:rhs=(visit(tree[1]),visit(tree[2]))
        counts[lhs,rhs]+=1;totals[lhs]+=1;return lhs
    for tree in trees:
        if visit(tree)!=start:raise ValueError('Every training tree must have the declared root')
    return grammar([(lhs,rhs,count/totals[lhs]) for (lhs,rhs),count in sorted(counts.items())],start)


def logadd(a,b):
    if a==-math.inf:return b
    if b==-math.inf:return a
    return max(a,b)+math.log1p(math.exp(-abs(a-b)))


def parse(model,words,max_tokens=60):
    model=grammar(model['rules'],model['start'])
    if not isinstance(words,(list,tuple)) or type(max_tokens) is not int or max_tokens<1:raise ValueError('Tokens and positive budget required')
    words=[symbol(w) for w in words];n=len(words)
    if n>max_tokens:raise ValueError('Explicit teaching token budget exceeded; input was not truncated')
    chart={};back={};attempts=0
    lexical=[r for r in model['rules'] if len(r[1])==1 and r[2]>0]
    binary=[r for r in model['rules'] if len(r[1])==2 and r[2]>0]
    for i,word in enumerate(words):
        for lhs,(terminal,),p in lexical:
            if word==terminal:chart[i,i+1,lhs]=(math.log(p),math.log(p),1);back[i,i+1,lhs]=word
    for width in range(2,n+1):
        for i in range(n-width+1):
            j=i+width
            for split in range(i+1,j):
                for lhs,(left,right),p in binary:
                    attempts+=1;a=chart.get((i,split,left));b=chart.get((split,j,right))
                    if a is None or b is None:continue
                    key=(i,j,lhs);old=chart.get(key,(-math.inf,-math.inf,0));weight=math.log(p)
                    best=weight+a[0]+b[0];mass=weight+a[1]+b[1]
                    chart[key]=(max(old[0],best),logadd(old[1],mass),old[2]+a[2]*b[2])
                    if best>old[0]:back[key]=(split,left,right)
    root=(0,n,model['start']);value=chart.get(root)
    cells=[{'start':i,'end':j,'label':x,'best_log_probability':v[0],'inside_log_probability':v[1],'positive_tree_count':v[2]} for (i,j,x),v in sorted(chart.items())]
    if value is None:return {'status':'no_positive_parse','tree':None,'best_log_probability':None,'inside_log_probability':None,'positive_tree_count':0,'chart':cells,'binary_rule_attempts':attempts}
    def recover(i,j,lhs):
        entry=back[i,j,lhs]
        if j==i+1:return (lhs,entry)
        split,left,right=entry;return (lhs,recover(i,split,left),recover(split,j,right))
    return {'status':'ok','tree':recover(*root),'best_log_probability':value[0],'inside_log_probability':value[1],
            'positive_tree_count':value[2],'chart':cells,
            'binary_rule_attempts':attempts}


def tree_probability(model,tree):
    model=grammar(model['rules'],model['start']);weights={(lhs,rhs):p for lhs,rhs,p in model['rules']}
    def visit(node):
        if not isinstance(node,(list,tuple)) or len(node) not in (2,3):raise ValueError('CNF tree required')
        if len(node)==2:
            lhs,word=map(symbol,node);return lhs,[word],weights.get((lhs,(word,)),0.)
        lhs,a,b=node;symbol(lhs);left,lwords,lp=visit(a);right,rwords,rp=visit(b)
        return lhs,lwords+rwords,weights.get((lhs,(left,right)),0.)*lp*rp
    label,words,p=visit(tree)
    if label!=model['start']:raise ValueError('Wrong root')
    return {'words':words,'probability':p}


def demo():
    rules=[('S',('NP','VP'),1),('NP',('I',),.2),('NP',('DET','N'),.5),('NP',('NP','PP'),.3),
           ('VP',('V','NP'),.6),('VP',('VP','PP'),.4),('PP',('P','NP'),1),('DET',('the',),.5),('DET',('a',),.5),
           ('N',('man',),.5),('N',('telescope',),.5),('V',('saw',),1),('P',('with',),1)]
    model=grammar(rules);words=['I','saw','the','man','with','a','telescope'];result=parse(model,words)
    branching=grammar([('S',('S','S'),.75),('S',('a',),.25)])
    masses=[math.exp(parse(branching,['a']*n)['inside_log_probability']) for n in range(1,11)]
    extinction=[0.]
    for _ in range(30):extinction.append(.25+.75*extinction[-1]**2)
    return {'rules':rules,'words':words,'result':result,'tree_check':tree_probability(model,result['tree']),
            'unknown':parse(model,['I','saw','birds']),'empty':parse(model,[]),
            'branching_counterexample':{'binary_probability':.75,'terminal_probability':.25,'length_masses_1_to_10':masses,'partial_mass':sum(masses),'finite_height_probabilities':extinction,'least_fixed_point':1/3},
            'scope':'Original CNF grammar and seven-token attachment ambiguity; exact positive derivation count, log-space Viterbi and inside. No epsilon/unary closure, treebank preprocessing or benchmark. Locally normalized rules may leave probability on infinite derivations.'}
if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2,allow_nan=False))
