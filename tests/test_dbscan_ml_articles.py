from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,json,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'dbscan.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'article'};exec(CODE,N)
POINTS=((-1,0),(F(-3,2),0),(F(-3,2),F(1,4)),(F(-3,2),F(-1,4)),
        (1,0),(F(3,2),0),(F(3,2),F(1,4)),(F(3,2),F(-1,4)),(0,0),(4,4))


def reference(points,radius,m):
    # Gram polarization for distances; Boolean matrix transitive closure of
    # directed density reachability, rather than a core-graph traversal.
    n=len(points)
    dot=lambda p,q:sum(a*b for a,b in zip(p,q))
    near=[[dot(p,p)+dot(q,q)-2*dot(p,q)<=radius**2 for q in points] for p in points]
    core=[sum(row)>=m for row in near]
    reach=[[core[i] and near[i][j] for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):reach[i][j]=reach[i][j] or (reach[i][k] and reach[k][j])
    components=sorted({tuple(j for j in range(n) if core[j] and reach[i][j]) for i in range(n) if core[i]})
    memberships=tuple(tuple(k for k,c in enumerate(components) if reach[c[0]][i]) for i in range(n))
    return dict(labels=tuple(row[0] if row else -1 for row in memberships),
                core=tuple(i for i in range(n) if core[i]),core_components=tuple(components),
                border=tuple(i for i in range(n) if not core[i] and memberships[i]),
                noise=tuple(i for i in range(n) if not memberships[i]),memberships=memberships,
                neighbors=tuple(tuple(j for j in range(n) if row[j]) for row in near))


class DBSCANTests(unittest.TestCase):
    def test_independent_directed_closure(self):
        datasets=[(),((0,0),),((0,0),(0,0),(1,0)),POINTS]
        datasets += [tuple((F((i*3)%5,2),F((i*i+s)%7,3)) for i in range(7)) for s in range(4)]
        for points in datasets:
            for radius,m in ((F(0),2),(F(1),3),(F(5,3),4)):
                self.assertEqual(N['dbscan'](points,radius,m),reference(points,radius,m))

    def test_shared_border_and_refit_bridge(self):
        r=N['dbscan'](POINTS,1,4)
        self.assertEqual(r['core_components'],((0,1,2,3),(4,5,6,7)))
        self.assertEqual(r['neighbors'][8],(0,4,8));self.assertEqual(r['memberships'][8],(0,1))
        self.assertEqual(r['border'],(8,));self.assertEqual(r['noise'],(9,))
        self.assertEqual(N['dbscan'](POINTS,1,3)['core_components'],(tuple(range(9)),))
        self.assertEqual(N['dbscan'](POINTS+((0,0),),1,4)['core_components'],(tuple(range(9))+(10,),))
        self.assertEqual(N['dbscan'](((0,0),(1,0),(2,0)),1,2)['core_components'],((0,1,2),))

    def test_permutation_and_similarity_transforms(self):
        original=N['dbscan'](POINTS,1,4);order=(4,5,6,7,0,1,2,3,8,9)
        revised=N['dbscan'](tuple(POINTS[i] for i in order),1,4)
        self.assertEqual({frozenset(order[i] for i in c) for c in revised['core_components']},
                         set(map(frozenset,original['core_components'])))
        self.assertEqual({order[i] for i,v in enumerate(revised['labels']) if v==revised['labels'][8]},
                         {4,5,6,7,8})
        for a in (F(1,5),F(3)):
            moved=tuple((a*y+7,-a*x-2) for x,y in POINTS)
            self.assertEqual(N['dbscan'](moved,a,4),original)

    def test_boundary_duplicates_and_monotone_core(self):
        self.assertEqual(N['dbscan'](((2,2),)*4,0,4)['core'],(0,1,2,3))
        self.assertEqual(N['dbscan'](((2,2),),0,4)['noise'],(0,))
        pair=((0,0),(3,4))
        self.assertEqual(N['dbscan'](pair,5,2)['core'],(0,1))
        self.assertEqual(N['dbscan'](pair,F(499,100),2)['core'],())
        previous=set()
        for radius in (F(0),F(1,4),F(1),F(2),F(9)):
            current=set(N['dbscan'](POINTS,radius,4)['core'])
            self.assertLessEqual(previous,current);previous=current
        previous=set()
        for m in (12,5,4,3,1):
            current=set(N['dbscan'](POINTS,1,m)['core'])
            self.assertLessEqual(previous,current);previous=current

    def test_input_contract_and_preservation(self):
        rows=[[0,0],[1,0]];before=copy.deepcopy(rows);N['dbscan'](rows,1,2)
        self.assertEqual(rows,before)
        for points,r,m in [(None,1,2),([[0]],1,2),([[0,0,0]],1,2),([[0,True]],1,2),
                           ([[0,float('nan')]],1,2),([],True,1),([],1.0,1),([],-1,1),
                           ([],1,True),([],1,0),([],1,F(2)),([],1,2.0)]:
            with self.assertRaises(ValueError):N['dbscan'](points,r,m)
        self.assertEqual(N['dbscan']((),0,1),dict(labels=(),core=(),core_components=(),border=(),noise=(),memberships=(),neighbors=()))

    def test_bilingual_program_structure_and_stdout(self):
        en,zh=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(re.search(r'```python\n(.*?)\n```',zh,re.S)[1],CODE)
        self.assertEqual(re.findall(r'\$\$.*?\$\$',en,re.S),re.findall(r'\$\$.*?\$\$',zh,re.S))
        for doc in (en,zh):
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',doc),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(doc.count('<details>'),4)
            self.assertEqual(json.loads(doc.split('---',2)[1])['review'],'checked')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        expected=re.search(r'```text\n(.*?)\n```',en,re.S)[1]+'\n'
        self.assertEqual(out.getvalue(),expected)
        self.assertEqual(re.search(r'```text\n(.*?)\n```',zh,re.S)[1]+'\n',expected)


if __name__=='__main__':unittest.main()
