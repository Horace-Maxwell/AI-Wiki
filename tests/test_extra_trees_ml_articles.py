from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
import contextlib,copy,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'extra-trees.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def group_error(indices,y):
    # Pairwise identity: within-group SSE = sum of pair differences squared / group size.
    return sum(((F(y[i])-y[j])**2 for i,j in combinations(indices,2)),F())/len(indices)


def partition_reference(X,y,j,t):
    groups=(tuple(i for i,row in enumerate(X) if row[j]<=t),
            tuple(i for i,row in enumerate(X) if row[j]>t))
    means=tuple(sum((F(y[i]) for i in ids),F())/len(ids) for ids in groups)
    mse=sum((group_error(ids,y) for ids in groups),F())/len(y)
    return means,mse


def discrete_law(X,y,G):
    # Start with possible rank partitions, count their grid mass by integer inequalities.
    xs=tuple(F(row[0]) for row in X);lo=min(xs);hi=max(xs)
    if lo==hi or len(set(y))==1:
        return ((F(1),tuple(F(sum(y),len(y)) for _ in y)),)
    values=sorted(set(xs));law=[]
    for a,b in zip(values,values[1:]):
        mass=sum(2*G*(a-lo)<=(2*r+1)*(hi-lo)<2*G*(b-lo) for r in range(G))
        if not mass:continue
        left=tuple(i for i,x in enumerate(xs) if x<=a);right=tuple(i for i,x in enumerate(xs) if x>=b)
        means=tuple(sum((F(y[i]) for i in ids),F())/len(ids) for ids in (left,right))
        pred=tuple(means[0] if i in left else means[1] for i in range(len(y)))
        law.append((F(mass,G),pred))
    assert sum(p for p,z in law)==1
    return tuple(law)


class ExtraTreesTests(unittest.TestCase):
    def test_candidate_loss_and_optimum_against_pairwise_sse(self):
        rng=random.Random(318)
        for n in (2,5,8):
            for d in (1,3):
                for rep in range(2):
                    X=tuple(tuple(rng.randrange(-3,8) for j in range(d)) for i in range(n))
                    y=tuple(rng.randrange(-4,9) for _ in range(n))
                    model=N['fit_stumps'](X,y,trees=4,max_features=d,grid=7,seed=rep)
                    for candidates,chosen in zip(model['candidates'],model['stumps']):
                        if candidates:
                            self.assertEqual(len({s.feature for s in candidates}),len(candidates))
                            self.assertEqual(chosen,min(candidates,key=lambda s:(s.mse,s.feature,s.threshold)))
                        for s in candidates:
                            means,mse=partition_reference(X,y,s.feature,s.threshold)
                            self.assertEqual((s.left_mean,s.right_mean,s.mse),(*means,mse))
                            lo=min(row[s.feature] for row in X);hi=max(row[s.feature] for row in X)
                            r=(s.threshold-lo)*14/(hi-lo)
                            self.assertEqual(r.denominator,1);self.assertIn(r.numerator,range(1,14,2))
                    scores=[]
                    for j in range(d):
                        vals=sorted(set(row[j] for row in X))
                        for a,b in zip(vals,vals[1:]):
                            t=F(a+b,2);means,mse=partition_reference(X,y,j,t);scores.append((mse,j,t))
                    best=N['best_stump'](X,y)
                    if len(set(y))>1 and scores:self.assertEqual((best.mse,best.feature,best.threshold),min(scores))
                    for s in model['stumps']:self.assertLessEqual(best.mse,s.mse)

    def test_visible_competition_and_no_hidden_threshold_search(self):
        X=((0,0),(1,1),(9,2),(10,3));y=(0,0,10,10)
        model=N['fit_stumps'](X,y,3,2,10,6)
        self.assertEqual(tuple(s.feature for s in model['stumps']),(0,0,1))
        self.assertEqual(tuple(s.mse for s in model['stumps']),(0,F(50,3),0))
        self.assertEqual(N['predict'](model,X),(F(10,9),F(10,9),F(70,9),F(10)))
        self.assertEqual(N['best_stump'](X,y).mse,0)
        self.assertGreater(model['stumps'][1].mse,0)
        # All features considered still leaves randomness in the thresholds.
        self.assertNotEqual(N['fit_stumps'](X,y,3,2,10,5)['candidates'],model['candidates'])

    def test_exact_ensemble_expectation_from_partition_histories(self):
        examples=[(((0,),(1,),(9,),(10,)),(0,0,10,10),10),
                  (((0,),(0,),(2,),(5,)),(0,2,4,9),4),
                  (((0,),(2,),(4,)),(0,4,1),2),
                  (((1,),(1,)),(0,4),3)]
        for X,y,G in examples:
            law=discrete_law(X,y,G)
            means=tuple(sum((p*z[i] for p,z in law),F()) for i in range(len(y)))
            single=sum((p*sum((z[i]-y[i])**2 for i in range(len(y)))/len(y) for p,z in law),F())
            for B in (1,2,3):
                expected=F()
                for histories in product(law,repeat=B):
                    weight=F(1)
                    for p,z in histories:weight*=p
                    pred=tuple(sum((z[i] for p,z in histories),F())/B for i in range(len(y)))
                    expected+=weight*sum((a-b)**2 for a,b in zip(pred,y))/len(y)
                got=N['grid_summary'](X,y,G,B)
                self.assertEqual(got['mean_predictions'],means)
                self.assertEqual(got['single_mse'],single)
                self.assertEqual(got['expected_ensemble_mse'],expected)
        main=N['grid_summary'](examples[0][0],examples[0][1],10,3)
        self.assertEqual((main['single_mse'],main['mean_mse'],main['expected_ensemble_mse']),
                         (F(10,3),F(5,9),F(40,27)))

    def test_uniform_value_range_is_not_uniform_rank_gap(self):
        y=(0,0,10,10);X=((0,),(1,),(9,),(10,))
        law=discrete_law(X,y,10)
        self.assertEqual(tuple(p for p,z in law),(F(1,10),F(4,5),F(1,10)))
        transformed=discrete_law(((0,),(1,),(2,),(3,)),y,10)
        self.assertEqual(tuple(p for p,z in transformed),(F(3,10),F(2,5),F(3,10)))
        self.assertNotEqual(N['grid_summary'](X,y),N['grid_summary'](((0,),(1,),(2,),(3,)),y))
        # Midpoint exactly equals an observed value; <= sends it to the left.
        self.assertEqual(tuple(p for p,z in discrete_law(((0,),(1,),(2,)),(0,4,9),1)),(F(1),))
        s=N['fit_stumps'](((0,),(1,),(2,)),(0,4,9),1,1,1,0)['stumps'][0]
        self.assertEqual((s.threshold,s.left_mean,s.right_mean),(F(1),F(2),F(9)))

    def test_constant_columns_targets_and_zero_gain(self):
        X=((3,0),(3,1),(3,2),(3,3));y=(0,1,1,0)
        out=N['fit_stumps'](X,y,2,2,1,0)
        self.assertTrue(all(len(c)==1 and c[0].feature==1 for c in out['candidates']))
        self.assertEqual(out['stumps'][0].mse,F(1,4))
        self.assertIsNotNone(out['stumps'][0].feature) # zero gain is accepted
        for data,targets in [(((1,),(1,)),(0,4)),(((0,),(1,)),(5,5)),(((1,),),(7,))]:
            got=N['fit_stumps'](data,targets,2)
            self.assertEqual(got['candidates'],((),()))
            self.assertTrue(all(s.feature is None for s in got['stumps']))

    def test_positive_affine_changes_reproducibility_and_input_copy(self):
        X=[(0,0),(1,1),(9,2),(10,3)];y=[0,0,10,10];before=copy.deepcopy((X,y))
        original=N['fit_stumps'](X,y,4,2,10,6)
        self.assertEqual(original,N['fit_stumps'](X,y,4,2,10,6))
        shifted=N['fit_stumps']([(3*a+7,2*b-5) for a,b in X],[4*v-2 for v in y],4,2,10,6)
        for aa,bb in zip(original['candidates'],shifted['candidates']):
            for a,b in zip(aa,bb):
                slope,intercept=(3,7) if a.feature==0 else (2,-5)
                self.assertEqual(b.threshold,slope*a.threshold+intercept)
                self.assertEqual(b.mse,16*a.mse)
        self.assertEqual((X,y),before)
        self.assertEqual(N['predict'](original,[]),())

    def test_max_features_really_limits_proposals(self):
        X=((0,0,0),(1,2,3),(2,4,6));y=(0,5,1)
        for k in (1,2,3):
            out=N['fit_stumps'](X,y,5,k,3,4)
            self.assertTrue(all(len(c)==k for c in out['candidates']))
            for c in out['candidates']:self.assertEqual(tuple(s.feature for s in c),tuple(sorted(s.feature for s in c)))
        # Candidate threshold generation is target independent when neither target is constant.
        a=N['fit_stumps'](X,y,3,3,7,2);b=N['fit_stumps'](X,(8,1,3),3,3,7,2)
        self.assertEqual(tuple(tuple((s.feature,s.threshold) for s in c) for c in a['candidates']),
                         tuple(tuple((s.feature,s.threshold) for s in c) for c in b['candidates']))

    def test_invalid_inputs_and_explicit_model_contract(self):
        for X,y in [((),()),(((0,),),()),(((0,),()),(1,2)),(((True,),),(0,)),(((0,),),(False,)),(((0.0,),),(1,))]:
            with self.assertRaises(ValueError):N['fit_stumps'](X,y)
        for name in ('trees','max_features','grid'):
            for bad in (0,-1,True,1.0):
                with self.assertRaises(ValueError):N['fit_stumps'](((0,),(1,)),(0,1),**{name:bad})
        with self.assertRaises(ValueError):N['fit_stumps'](((0,),),(1,),max_features=2)
        with self.assertRaises(ValueError):N['fit_stumps'](((0,),),(1,),seed=True)
        with self.assertRaises(ValueError):N['grid_summary'](((0,0),),(1,))
        model=N['fit_stumps'](((0,),),(1,))
        for q in (None,[()],[(0,1)],[(float('nan'),)]):
            with self.assertRaises(ValueError):N['predict'](model,q)

    def test_bilingual_code_output_and_structure(self):
        self.assertEqual(CODE,fence('zh','python'))
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        for lang in ('en','zh'):
            self.assertEqual(out.getvalue().rstrip(),fence(lang,'text'))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',article_text(lang)),
                ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'^\$\$(.*?)\$\$$',article_text('en'),re.M),
                         re.findall(r'^\$\$(.*?)\$\$$',article_text('zh'),re.M))


if __name__=='__main__':unittest.main()
