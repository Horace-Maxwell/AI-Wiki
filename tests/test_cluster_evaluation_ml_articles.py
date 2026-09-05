from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,permutations
import contextlib,copy,io,json,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'cluster-evaluation.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'article'};exec(CODE,N)


def raw_pair_agreement(u,v):
    pairs=list(combinations(range(len(u)),2))
    return F(sum((u[i]==u[j])==(v[i]==v[j]) for i,j in pairs),len(pairs))


def permutation_reference(u,v):
    # Actual null distribution over all index permutations, no contingency
    # table or closed-form expected overlap.
    values=[raw_pair_agreement(u,tuple(v[i] for i in p)) for p in permutations(range(len(v)))]
    expected=sum(values)/len(values)
    return F(1) if expected==1 else (raw_pair_agreement(u,v)-expected)/(1-expected)


class ClusterEvaluationTests(unittest.TestCase):
    def test_ari_against_finite_permutation_null(self):
        partitions=[(0,0,1,1),(0,0,0,1),(0,1,2,3),(0,0,0,0),(0,1,0,2),(1,2,2,3)]
        cases=[(u,partitions[(i+step)%len(partitions)]) for i,u in enumerate(partitions) for step in (0,1,3)]
        for u,v in cases:
            r=N['adjusted_rand'](u,v)
            self.assertEqual(r['score'],permutation_reference(u,v))
            self.assertEqual(r['score'],N['adjusted_rand'](v,u)['score'])
            self.assertEqual(r['score'],N['adjusted_rand'](tuple(7*x-5 for x in u),v)['score'])
        self.assertEqual(N['adjusted_rand']((0,0,1,1),(0,1,0,1))['score'],F(-1,2))

    def test_analytic_silhouette_cases(self):
        r=N['silhouette']((0,1,10,11),(0,0,1,1))
        self.assertEqual(r['rows'],((1,F(21,2),F(19,21)),(1,F(19,2),F(17,19)),
                                     (1,F(19,2),F(17,19)),(1,F(21,2),F(19,21))))
        self.assertEqual(r['mean'],F(359,399))
        self.assertEqual(N['silhouette']((0,1,10,11),(0,1,0,1))['mean'],F(-9,20))
        self.assertEqual(N['silhouette']((0,0,0),(0,0,1))['rows'],((0,0,0),(0,0,0),(None,0,0)))
        self.assertEqual(N['silhouette']((0,0,10),(0,0,1))['mean'],F(2,3))

    def test_similarity_and_label_invariance(self):
        xs=(0,1,10,11);labels=(0,0,1,1);r=N['silhouette'](xs,labels)
        for scale,shift in [(F(1,3),-2),(F(-5),9)]:
            transformed=N['silhouette'](tuple(scale*x+shift for x in xs),(4,4,-2,-2))
            self.assertEqual(transformed['mean'],r['mean'])
            self.assertEqual(transformed['rows'],tuple((a*abs(scale),b*abs(scale),s) for a,b,s in r['rows']))

    def test_noise_coverage_and_undefined_scores(self):
        xs=(0,1,10,11,100);p=(0,0,1,1,-1);r=(0,1,0,1,2)
        allrows=N['evaluate'](xs,p,r);kept=N['evaluate'](xs,p,r,True)
        self.assertEqual((allrows['coverage'],allrows['silhouette']['mean'],allrows['ari']['score']),
                         (1,F(1436,1995),F(-1,4)))
        self.assertEqual((kept['kept'],kept['coverage'],kept['silhouette']['mean'],kept['ari']['score']),
                         ((0,1,2,3),F(4,5),F(359,399),F(-1,2)))
        self.assertEqual(N['evaluate']((0,1),(-1,-1),(0,1),True),dict(kept=(),coverage=F(0),silhouette=None,ari=None))
        one=N['evaluate']((0,1),(0,-1),(8,9),True);self.assertEqual(one['coverage'],F(1,2))
        self.assertIsNone(one['ari']);self.assertIsNone(one['silhouette'])

    def test_contracts_and_preservation(self):
        xs=[0,1,10,11];p=[0,0,1,1];r=[0,1,0,1];before=copy.deepcopy((xs,p,r))
        N['evaluate'](xs,p,r);self.assertEqual((xs,p,r),before)
        for args in [([],[],[]),([0],[0,1],[0]),([0,True],[0,1],[0,1]),([0,float('nan')],[0,-1],[0,1],True),([0,1],[0,True],[0,1]),([0,1],[0,1],[0,1],1)]:
            with self.assertRaises(ValueError):N['evaluate'](*args)
        for args in [([0,1],[0,0]),([0,1],[0,1]),([0,1,2],[0,1]),(None,[])]:
            with self.assertRaises(ValueError):N['silhouette'](*args)
        for args in [([],[]),([0],[1]),([0,1],[1]),([0,True],[1,2])]:
            with self.assertRaises(ValueError):N['adjusted_rand'](*args)

    def test_bilingual_structure_program_and_stdout(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',docs[1],re.S)[1])
        self.assertEqual(*[re.findall(r'\$\$.*?\$\$',doc,re.S) for doc in docs])
        for doc in docs:
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',doc),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(doc.count('<details>'),4)
            self.assertEqual(json.loads(doc.split('---',2)[1])['review'],'checked')
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for doc in docs:self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',doc,re.S)[1]+'\n')


if __name__=='__main__':unittest.main()
