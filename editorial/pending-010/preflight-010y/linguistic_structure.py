"""Original structural ambiguity and agreement examples, not a trained parser.

Two supplied analyses of one sentence. Validates constituency yields/spans and
basic dependency trees; an annotation view does not assert real-world meaning.
"""
import json
import re


def node(label,*children):
    return (label,tuple(children))


def tree_info(tree,expected_tokens=None):
    if not isinstance(tree,tuple):raise ValueError('A labeled tuple root is required')
    leaves=[];spans=[];parts=[]
    def visit(current,depth):
        if depth>64:raise ValueError('Teaching tree depth limit exceeded')
        if isinstance(current,str):
            if not current or any(c.isspace() or c in '()' for c in current):raise ValueError('Each leaf must be one unbracketed token')
            leaves.append(current);parts.append(current);return
        if not isinstance(current,tuple) or len(current)!=2:raise ValueError('Nodes are (label, children) tuples')
        label,children=current
        if not isinstance(label,str) or not re.fullmatch(r'[A-Z][A-Z0-9-]*',label) or not isinstance(children,tuple) or not children:raise ValueError('Nonempty labeled nodes required')
        begin=len(leaves);parts.append('('+label)
        for child in children:parts.append(' ');visit(child,depth+1)
        parts.append(')');spans.append([label,begin,len(leaves)])
    visit(tree,0)
    if expected_tokens is not None and tuple(leaves)!=tuple(expected_tokens):raise ValueError('Leaves do not match the supplied token sequence')
    return {'tokens':leaves,'spans_half_open':spans,'brackets':''.join(parts)}


def dependency_info(heads,relations):
    heads=list(heads);relations=list(relations);n=len(heads)
    if not 1<=n<=256 or len(relations)!=n:raise ValueError('Equal, bounded, nonempty annotation arrays required')
    if any(type(h) is not int or h < -1 or h>=n for h in heads):raise ValueError('Heads use zero-based word indices and -1 for ROOT')
    if any(not isinstance(r,str) or not r for r in relations):raise ValueError('A relation is required for every word')
    roots=[i for i,h in enumerate(heads) if h==-1]
    if len(roots)!=1:raise ValueError('A basic dependency tree needs exactly one root word')
    if any((h==-1)!=(r=='root') for h,r in zip(heads,relations)):raise ValueError('The root relation must match the ROOT edge')
    maximum_depth=0
    for start in range(n):
        seen=set();current=start
        while current!=-1:
            if current in seen:raise ValueError('Dependency cycle')
            seen.add(current);current=heads[current]
        maximum_depth=max(maximum_depth,len(seen)-1)
    return {'root':roots[0],'word_edges':n-1,'maximum_depth':maximum_depth,
            'edges':[{'head':h,'dependent':i,'relation':relations[i]} for i,h in enumerate(heads) if h!=-1]}


def unify(left,right):
    """Intersect shared finite feature domains; an omitted feature is unconstrained."""
    for mapping in [left,right]:
        if not isinstance(mapping,dict):raise ValueError('Feature dictionaries required')
        for key,values in mapping.items():
            if not isinstance(key,str) or not key or not isinstance(values,(set,frozenset)) or not values or any(not isinstance(v,str) or not v for v in values):raise ValueError('Nonempty sets of feature values required')
    result={}
    for key in sorted(left.keys()|right.keys()):
        values=left[key]&right[key] if key in left and key in right else left.get(key,right.get(key))
        if not values:return None
        result[key]=frozenset(values)
    return result


def number_readings(noun,verb):
    # A supplied third-person, present-tense English lexicon, not a universal rule.
    nouns={'fish':['Sing','Plur'],'cat':['Sing'],'cats':['Plur']}
    verbs={'swims':'Sing','swim':'Plur'}
    if noun not in nouns or verb not in verbs:raise ValueError('Word outside the miniature lexicon')
    results=[]
    for value in nouns[noun]:
        merged=unify({'Number':{value}},{'Number':{verbs[verb]}})
        if merged is not None:results.append({key:sorted(v) for key,v in merged.items()})
    return results


def examples():
    subject=node('NP',node('PN','Maya'));verb=node('V','photographed')
    scientist=node('NP',node('D','the'),node('N','scientist'))
    drone=node('NP',node('D','the'),node('N','drone'));phrase=node('PP',node('P','with'),drone)
    verb_attachment=node('S',subject,node('VP',verb,scientist,phrase))
    noun_attachment=node('S',subject,node('VP',verb,node('NP',scientist,phrase)))
    words=['Maya','photographed','the','scientist','with','the','drone']
    return words,{'verb_attachment':verb_attachment,'noun_attachment':noun_attachment}


def annotations(attachment):
    if attachment not in ['verb_attachment','noun_attachment']:raise ValueError('Unknown supplied reading')
    return [1,-1,3,1,6,6,1 if attachment=='verb_attachment' else 3],['nsubj','root','det','obj','case','det','obl' if attachment=='verb_attachment' else 'nmod']


def annotation_view(words,heads,relations):
    info=dependency_info(heads,relations)
    if len(words)!=len(heads) or any(not isinstance(w,str) or not w for w in words):raise ValueError('One surface token per annotation required')
    root=info['root']
    def dependents(relation):return [words[i] for i,h in enumerate(heads) if h==root and relations[i]==relation]
    return {'predicate_surface':words[root],'subjects':dependents('nsubj'),'objects':dependents('obj'),'obliques':dependents('obl'),
            'nominal_modifiers':[{'head':words[h],'modifier':words[i]} for i,h in enumerate(heads) if h!=-1 and relations[i]=='nmod']}


def demo():
    words,trees=examples();readings={}
    for name,tree in trees.items():
        heads,relations=annotations(name)
        readings[name]={'constituency':tree_info(tree,words),'dependency':dependency_info(heads,relations),
                        'heads':heads,'relations':relations,'annotation_view':annotation_view(words,heads,relations)}
    return {'sentence':' '.join(words),'tokens':len(words),'supplied_analyses':len(readings),'readings':readings,
            'agreement':{noun+' '+verb:number_readings(noun,verb) for noun,verb in [('fish','swim'),('fish','swims'),('cat','swim'),('cats','swim')]},
            'scope':'Two supplied analyses, not an exhaustive parse forest or a prediction. Basic dependency trees only; enhanced UD can be a graph. Surface subjects/objects are not automatically semantic agents/patients. Number lexicon is restricted to third-person present-tense English.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2))
