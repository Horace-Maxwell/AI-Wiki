import itertools
import math
import unittest
import numpy as np
import recsys
import cf
import mf
import implicit
import content
import fm


class Recommendation(unittest.TestCase):
    def test_candidate_ceiling(self):
        rows=recsys.demo()['rows'];self.assertEqual([r['recall_at_2'] for r in rows],[0,0,1]);self.assertEqual(rows[1]['candidate_recall'],0)
    def test_time_boundary(self):
        self.assertEqual(recsys.before([('u',0,9),('u',1,10),('u',2,11)],10),[('u',0,9),('u',1,10)])
    def test_future_invariance(self):
        e=recsys.fixture();self.assertEqual(recsys.recommend(e,'Ada',10),recsys.recommend(e+[('Ada',6,100)]*100,'Ada',10))
    def test_eligibility(self):
        self.assertEqual(recsys.recommend(recsys.fixture(),'Ada',10)['eligible'],[1,2,3,5])
    def test_counts(self):
        d=recsys.demo();self.assertEqual((d['past_events'],d['future_events'],d['honest_count'],d['future_leaky_count']),(20,12,2,14))
    def test_cold_user_and_empty(self):
        self.assertEqual(recsys.recommend([], 'new',10)['recommendations'],[0,1]);self.assertEqual(recsys.recommend([], 'new',10,pool=0)['recommendations'],[]);self.assertIsNone(recsys.recall([],[]))
    def test_invalid(self):
        with self.assertRaises(ValueError):recsys.recommend([], 'u',10,pool=-1)
        with self.assertRaises(ValueError):recsys.eligible([recsys.ITEMS[0]]*2,set(),10)


class CollaborativeFiltering(unittest.TestCase):
    def test_corated_hand(self):
        r=np.array([[5,5,1],[1,1,5],[np.nan,4,2]],float)
        s,n=cf.similarity(r,shrinkage=0);self.assertAlmostEqual(s[0,1],1);self.assertEqual(n[0,1],2)
        shrunk,_=cf.similarity(r,shrinkage=2);self.assertAlmostEqual(shrunk[0,1],.5)
    def test_missing_is_not_zero(self):
        r=np.array([[5,np.nan],[1,3]],float);np.testing.assert_allclose(cf.means(r),[5,2]);np.testing.assert_allclose(cf.means(np.nan_to_num(r)),[2.5,2])
    def test_independent_pair_loop(self):
        d=cf.demo();r=np.array([[np.nan if v is None else v for v in row] for row in d['ratings']]);means=[sum(x for x in row if np.isfinite(x))/sum(np.isfinite(row)) for row in r]
        a=[];b=[]
        for u,row in enumerate(r):
            if np.isfinite(row[1]) and np.isfinite(row[2]):a.append(row[1]-means[u]);b.append(row[2]-means[u])
        expected=sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(y*y for y in b));self.assertAlmostEqual(expected,d['raw_similarities'][1])
    def test_weighted_prediction(self):
        d=cf.demo();p=d['prediction'];self.assertEqual(p['neighbors'],[0,1]);self.assertAlmostEqual(p['value'],(5*p['weights'][0]+4*p['weights'][1])/sum(p['weights']));self.assertGreaterEqual(p['value'],4);self.assertLessEqual(p['value'],5)
    def test_no_neighbors_fallback(self):
        d=cf.demo();self.assertAlmostEqual(d['no_neighbors']['value'],10/3)
        r=np.array([[np.nan,np.nan],[2,4]],float);self.assertEqual(cf.predict(r,0,0)['value'],3)
    def test_constant_and_symmetry(self):
        s,n=cf.similarity(np.full((3,3),2.));np.testing.assert_array_equal(s,0);np.testing.assert_array_equal(n,n.T)
    def test_invalid(self):
        for r in [[],[[np.nan]],[[np.inf]]]:
            with self.assertRaises(ValueError):cf.similarity(r)
        with self.assertRaises(ValueError):cf.predict([[1,2]],0,1,k=-1)


class MatrixFactorization(unittest.TestCase):
    def test_als_monotone(self):
        truth,r,test=mf.fixture();m,h=mf.fit(r);self.assertTrue(np.all(np.diff(h)<=1e-9));self.assertLess(h[-1],h[0]/10)
    def test_normal_equation(self):
        r=np.array([[1.,np.nan,3.],[2.,4.,np.nan]])
        model,h=mf.fit(r,rank=1,steps=1,regularization=.2);mu,bu,bi,p,q=model
        for i in range(3):
            seen=np.isfinite(r[:,i]);a=np.column_stack([np.ones(seen.sum()),p[seen]]);z=np.r_[bi[i],q[i]]
            np.testing.assert_allclose((a.T@a+.2*np.eye(2))@z,a.T@(r[seen,i]-mu-bu[seen]),atol=1e-12)
    def test_global_penalty(self):
        r=np.array([[1.,np.nan],[np.nan,2.]]);model=(0.,np.zeros(2),np.zeros(2),np.ones((2,1)),np.ones((2,1)))
        self.assertAlmostEqual(mf.objective(r,model,.5),3.)
    def test_holdout(self):
        d=mf.demo();self.assertEqual((d['train_count'],d['test_count']),(164,88));self.assertLess(d['test_rmse'][2],.12);self.assertGreater(d['test_rmse'][2],d['train_rmse'])
    def test_empty_row_column(self):
        r=np.array([[1.,2.,np.nan],[np.nan,np.nan,np.nan]])
        model,h=mf.fit(r,rank=1,steps=2);np.testing.assert_equal(model[3][1],0);np.testing.assert_equal(model[4][2],0);self.assertTrue(np.isfinite(mf.predict(model)).all())
    def test_rotation_invariance(self):
        _,r,_=mf.fixture();m,h=mf.fit(r,steps=1);mu,bu,bi,p,q=m;rot=np.array([[0.,-1.],[1.,0.]])
        np.testing.assert_allclose(mf.predict(m),mf.predict((mu,bu,bi,p@rot,q@rot)),atol=1e-12)
    def test_reproducible(self):
        _,r,_=mf.fixture();a,_=mf.fit(r,steps=2);b,_=mf.fit(r,steps=2);np.testing.assert_array_equal(mf.predict(a),mf.predict(b))
    def test_invalid(self):
        with self.assertRaises(ValueError):mf.fit([[np.nan]])
        with self.assertRaises(ValueError):mf.fit([[1]],regularization=0)


class ImplicitFeedback(unittest.TestCase):
    def test_preference_confidence(self):
        p,c=implicit.signals([[0,1,5]],alpha=4);np.testing.assert_equal(p,[[0,1,1]]);np.testing.assert_equal(c,[[1,5,21]])
    def test_fast_equals_dense(self):
        r=np.array([[0.,1.,3.],[4.,0.,1.]]);y=np.array([[1.,.2],[-.3,1.],[.4,.5]])
        got=implicit.solve_rows(r,y);p,c=implicit.signals(r)
        for u in range(len(r)):
            expected=np.linalg.solve(y.T@np.diag(c[u])@y+.2*np.eye(2),y.T@np.diag(c[u])@p[u]);np.testing.assert_allclose(got[u],expected)
    def test_list_input(self):
        np.testing.assert_allclose(implicit.solve_rows([[1.,0.]],[[1.],[1.]],alpha=1,regularization=1),[[.5]])
    def test_hand_confidence(self):
        np.testing.assert_allclose(implicit.demo()['confidence_example'],[.5,5/6])
    def test_monotone(self):
        h=implicit.demo()['history'];self.assertTrue(np.all(np.diff(h)<=1e-9));self.assertLess(h[-1],h[0]/10)
    def test_unobserved_terms_count(self):
        r=np.array([[1.,0.]]);x=np.array([[1.]]);y=np.array([[1.],[2.]])
        self.assertAlmostEqual(implicit.objective(r,x,y,regularization=.2),5.2)
    def test_cold_user(self):
        np.testing.assert_array_equal(implicit.demo()['cold_user'],[0,0])
    def test_exclude_consumed(self):
        d=implicit.demo();self.assertEqual(d['recommendations'][0],2);self.assertFalse(set(d['recommendations']) & {0,1})
    def test_invalid(self):
        for r in [[[-1]],[[np.nan]]]:
            with self.assertRaises(ValueError):implicit.fit(r)
        with self.assertRaises(ValueError):implicit.fit([[1]],regularization=0)


class ContentRecommendation(unittest.TestCase):
    def test_hand_ridge(self):
        model=content.fit([[1,0],[0,1]],[1,-1],regularization=1);np.testing.assert_allclose(model,[0,.5,-.5],atol=1e-12)
    def test_contributions_sum(self):
        d=content.demo();np.testing.assert_allclose(np.sum(d['explanation']['contributions'],axis=1)+d['explanation']['intercept'],d['scores'])
    def test_cold_items(self):
        d=content.demo();self.assertEqual(d['recommendations'][:2],[4,8]);self.assertFalse(set(d['recommendations'])&{0,1,2,3})
    def test_missing_feature_distinction(self):
        d=content.demo();self.assertEqual(*d['indistinguishable'])
    def test_zero_vector(self):
        np.testing.assert_array_equal(content.normalize([[0,0]]),[[0,0]]);d=content.demo();self.assertEqual(d['zero_feature_score'],d['profile'][0])
    def test_not_probability(self):
        self.assertLess(min(content.demo()['scores']),-1)
    def test_invalid(self):
        with self.assertRaises(ValueError):content.fit(np.empty((0,2)),[])
        with self.assertRaises(ValueError):content.fit([[1]],[1],regularization=0)
        with self.assertRaises(ValueError):content.normalize([[np.nan]])


class FactorizationMachines(unittest.TestCase):
    def test_pair_sum_identity(self):
        rng=np.random.default_rng(2);x=rng.normal(size=(5,4));m=(.3,rng.normal(size=4),rng.normal(size=(4,2)))
        expected=[m[0]+row@m[1]+sum(float(m[2][i]@m[2][j])*row[i]*row[j] for i in range(4) for j in range(i+1,4)) for row in x]
        np.testing.assert_allclose(fm.predict(x,m),expected,atol=1e-12)
    def test_list_gradient_input(self):
        m=(.2,np.array([.5,-.5]),np.array([[1.,2.],[2.,1.]]))
        a=fm.objective_gradient([[1.,2.]],[1.],m);b=fm.objective_gradient(np.array([[1.,2.]]),[1.],m)
        self.assertEqual(a[0],b[0])
        for x,y in zip(a[1],b[1]):np.testing.assert_array_equal(x,y)
    def test_hand_interaction(self):
        m=(.2,np.array([.5,-.5]),np.array([[1.,2.],[2.,1.]]));self.assertAlmostEqual(fm.predict([[1,2]],m)[0],7.7)
    def test_all_parameter_gradients(self):
        x=np.array([[1.,0.,2.],[0.,1.,-1.],[1.,1.,0.]]);y=np.array([1.,-1.,.5]);model=(.2,np.array([.1,.2,.3]),np.arange(6,dtype=float).reshape(3,2)/10)
        loss,grads=fm.objective_gradient(x,y,model,regularization=.07)
        for part,a in enumerate(model):
            for ix in np.ndindex(np.shape(a)):
                plus=[np.array(v,copy=True) for v in model];minus=[np.array(v,copy=True) for v in model];plus[part][ix]+=1e-5;minus[part][ix]-=1e-5
                fd=(fm.objective_gradient(x,y,plus,.07)[0]-fm.objective_gradient(x,y,minus,.07)[0])/2e-5
                self.assertAlmostEqual(fd,np.asarray(grads[part])[ix],places=8)
    def test_two_hot_matrix_factorization(self):
        v=np.array([[1.,2.],[-1.,.5],[.3,.4]]);x=np.array([[1.,0.,1.]])
        self.assertAlmostEqual(fm.predict(x,(0.,np.zeros(3),v))[0],v[0]@v[2])
    def test_zero_factors_stuck(self):
        x=np.array([[1.,1.]]);m=(0.,np.zeros(2),np.zeros((2,2)));_,g=fm.objective_gradient(x,np.array([1.]),m);np.testing.assert_equal(g[2],0)
    def test_training_and_heldout(self):
        d=fm.demo();self.assertEqual((d['train_count'],d['test_count']),(32,8));self.assertLess(d['loss'][1],d['loss'][0]/100);self.assertLess(d['test_rmse'][1],d['test_rmse'][0]);self.assertGreater(d['test_rmse'][1],d['train_rmse'])
    def test_zero_features(self):
        np.testing.assert_equal(fm.predict(np.zeros((2,3)),(2.,np.ones(3),np.ones((3,2)))),[2,2])
    def test_invalid(self):
        with self.assertRaises(ValueError):fm.fit([[1]],[1],rank=0)
        with self.assertRaises(ValueError):fm.fit([[1]],[np.nan])


if __name__=='__main__':unittest.main()
