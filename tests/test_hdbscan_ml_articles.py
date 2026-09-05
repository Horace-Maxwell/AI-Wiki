import contextlib
from fractions import Fraction as F
import io
from itertools import combinations
from pathlib import Path
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'hdbscan.mdx').read_text()


def program():
    code = re.findall(r'```python\n(.*?)\n```', article_text('en'), re.S)[0]
    namespace = {'__name__': 'article_example'}
    exec(compile(code, '<hdbscan article>', 'exec'), namespace)
    return namespace, code


def complete_graph_oracle(values, m, c):
    """Boolean matrix connectivity, then quotient component-time slabs."""
    x = tuple(map(F, values)); n = len(x)
    # Count radii directly rather than use a kth sorted neighbor.
    core = [min(r for r in {abs(a-b) for b in x}
                if sum(abs(a-b) <= r for b in x) >= m) for a in x]
    weights = {(i,j): max(core[i], core[j], abs(x[i]-x[j]))
               for i in range(n) for j in range(i+1,n)}
    slabs = []; previous = [frozenset(range(n))]; start = F(0)
    partitions = {}
    for w in sorted(set(weights.values()), reverse=True):
        end = 1/w
        slabs.extend((g,start,end) for g in previous if len(g) >= c)
        matrix = [[i == j or weights.get((min(i,j),max(i,j)), F(0)) < w
                   for j in range(n)] for i in range(n)]
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    matrix[i][j] |= matrix[i][k] and matrix[k][j]
        groups = {frozenset(j for j in range(n) if matrix[i][j]) for i in range(n)}
        partitions[w] = groups
        previous = sorted(groups,key=min); start=end
    # A slab is a whole interval occupied by one qualifying component.
    equivalence = [{i} for i in range(len(slabs))]
    def merge(a,b):
        ga = next(g for g in equivalence if a in g)
        gb = next(g for g in equivalence if b in g)
        if ga is not gb:
            ga.update(gb); equivalence.remove(gb)
    for i,(g,a,b) in enumerate(slabs):
        children = [j for j,(h,t,u) in enumerate(slabs) if t == b and h <= g]
        if len(children) == 1:
            merge(i,children[0])
    clusters = {}
    for eq in equivalence:
        first = min(eq,key=lambda j:slabs[j][1]); members,birth,_=slabs[first]
        score = sum((len(slabs[j][0])*(slabs[j][2]-slabs[j][1]) for j in eq),F(0))
        exits = {i:max(slabs[j][2] for j in eq if i in slabs[j][0]) for i in members}
        clusters[members] = dict(birth=birth, stability=score, exits=exits)
    return tuple(core), partitions, clusters


class HDBSCANArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns, cls.code = program(); cls.fit=staticmethod(cls.ns['hdbscan_1d'])

    def test_bilingual_program_and_stdout(self):
        self.assertEqual(self.code,re.findall(r'```python\n(.*?)\n```',article_text('zh'),re.S)[0])
        out=io.StringIO()
        with contextlib.redirect_stdout(out): exec(self.code,{'__name__':'__main__'})
        for lang in ('en','zh'):
            expected=re.findall(r'```text\n(.*?)\n```',article_text(lang),re.S)[0]
            self.assertEqual(out.getvalue().strip(),expected.strip())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),
                             ['intuition','theory','implementation','limitations','exercises','research'])

    def test_independent_complete_graph_slabs_and_all_antichains(self):
        cases=[([0,1,2,10,12,14,30],2,3),([0,1,2,3],1,2),
               ([0,1,4,5,10,11,14,15,100],2,2),([0,2,5,7,100,102],2,2),
               ([0,2,3,5,20,21],2,2),([0,2,7],3,2),([0,1],1,2),
               ([0,1,3,8,9,14],3,3),([0,1,3,8,9,14],6,2),
               ([F(0),F(1),F(5,2),F(7,2),F(13,2),F(15,2)],2,2)]
        for x,m,c in cases:
            model=self.fit(x,m,c); core,partitions,clusters=complete_graph_oracle(x,m,c)
            self.assertEqual(model['core'],core)
            for w,groups in model['levels']:
                self.assertEqual(set(map(frozenset,groups)),partitions[w])
            actual={frozenset(t['members']):dict(birth=t['birth'],stability=t['stability'],
                                               exits=dict(t['exits'])) for t in model['clusters']}
            self.assertEqual(actual,clusters)
            candidates=[(g,t['stability']) for g,t in clusters.items() if len(g)<len(x)]
            best=F(0)
            for mask in range(1<<len(candidates)):
                choice=[v for j,v in enumerate(candidates) if mask>>j&1]
                if all(not (a[0]&b[0]) for a,b in combinations(choice,2)):
                    best=max(best,sum((v[1] for v in choice),F(0)))
            self.assertEqual(model['score'],best)
            for i,label in enumerate(model['labels']):
                groups=[j for j in model['selected'] if i in model['clusters'][j]['members']]
                self.assertEqual(label,model['selected'].index(groups[0]) if groups else -1)

    def test_parent_children_tie_and_point_fallout(self):
        parent=self.fit([0,2,5,7,100,102])
        self.assertEqual(parent['labels'],(0,0,0,0,1,1))
        self.assertTrue(parent['clusters'][parent['selected'][0]]['children'])
        children=self.fit([0,1,4,5,10,11,14,15,100])
        self.assertEqual(children['labels'],(0,0,1,1,2,2,3,3,-1))
        tied=self.fit([0,1,F(5,2),F(7,2),F(13,2),F(15,2)])
        p=tied['clusters'][1]
        self.assertEqual(p['stability'],sum(tied['clusters'][j]['stability'] for j in p['children']))
        self.assertIn(1,tied['selected'])
        # Falling out after birth does not undo membership in a selected parent.
        dropout=self.fit([0,2,3,5,20,21])
        self.assertEqual(dict(dropout['clusters'][1]['exits']),{0:F(1,2),1:F(1),2:F(1),3:F(1,2)})
        self.assertEqual(dropout['labels'],(0,0,0,0,1,1))

    def test_self_count_and_simultaneous_ties(self):
        self.assertEqual(self.fit([0,2,10],1)['core'],(0,0,0))
        self.assertEqual(self.fit([0,2,10],2)['core'],(2,2,8))
        self.assertEqual(self.fit([0,2,10],3)['core'],(10,8,10))
        for order in ([0,1,2,3],[3,1,0,2],[2,0,3,1]):
            a=self.fit(order,1,2)
            self.assertEqual(len(a['clusters']),1)
            self.assertEqual(a['labels'],(-1,)*4)
            self.assertEqual(len(a['levels']),1)

    def test_transformations_and_input_preservation(self):
        x=[0,1,2,10,12,14,30]; orig=x[:]; a=self.fit(x,2,3)
        self.assertEqual(x,orig)
        for scale,shift in [(F(3),F(7)),(F(-2),F(5))]:
            b=self.fit([scale*t+shift for t in x],2,3)
            self.assertEqual(a['labels'],b['labels'])
            self.assertEqual(a['selected'],b['selected'])
            self.assertEqual(b['score'],a['score']/abs(scale))
        order=[6,2,0,4,1,5,3]; b=self.fit([x[i] for i in order],2,3)
        for i in range(len(x)):
            for j in range(len(x)):
                self.assertEqual(a['labels'][order[i]]==a['labels'][order[j]],b['labels'][i]==b['labels'][j])
            self.assertEqual(a['labels'][order[i]]==-1,b['labels'][i]==-1)

    def test_invalid_inputs_and_all_noise(self):
        for x in ([],[0],list(range(21)),[0,0],[0,True],[0,1.0],[0,'1'],{0,1}):
            with self.assertRaises(ValueError): self.fit(x)
        for m in (0,4,True,F(2)):
            with self.assertRaises(ValueError): self.fit([0,1,2],m,2)
        for c in (1,4,True,F(2)):
            with self.assertRaises(ValueError): self.fit([0,1,2],2,c)
        self.assertEqual(self.fit([0,1,2,10,12,14,30],2,7)['labels'],(-1,)*7)


if __name__=='__main__': unittest.main()
