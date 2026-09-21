"""Independent invariants, finite differences and explicit counterexamples."""
import unittest
import numpy as np
import dense,bi,sparse,hybrid,cross

class Dense(unittest.TestCase):
 def test_exact(self):self.assertEqual(dense.search([1,1],dense.VECTORS)['ids'],[3,5,0,4])
 def test_probes(self):
  d=dense.demo();self.assertEqual([r['comparisons'] for r in d['probes']],[3,7,8]);self.assertEqual([r['exact_overlap'] for r in d['probes']],[.5,1.,1.])
 def test_relevance_is_not_search_agreement(self):
  d=dense.demo();self.assertEqual(d['probes'][1]['exact_overlap'],1);self.assertEqual(d['probes'][1]['relevance_recall'],.75)
 def test_rotation_and_stale(self):
  d=dense.demo();self.assertEqual(d['fresh_ids'],d['exact']['ids']);self.assertEqual(d['unsafe_stale_ids'][0],8)
  with self.assertRaises(ValueError):dense.search([1,1],dense.VECTORS,versions=('new','old'))
 def test_zero(self):
  self.assertEqual(dense.search([0,0],dense.VECTORS)['ids'],[]);self.assertNotIn(6,dense.search([1,1],dense.VECTORS,k=9)['ids'])
 def test_stable_norm(self):np.testing.assert_allclose(dense.unit([[1e308,1e308],[1e-300,1e-300]]),np.full((2,2),2**-.5))
 def test_bad_input(self):
  for p in [0,4,1.5]:
   with self.assertRaises(ValueError):dense.search([1,1],dense.VECTORS,probes=p)
  with self.assertRaises(ValueError):dense.unit([[float('nan'),0]])

class Bi(unittest.TestCase):
 def test_uniform_loss(self):
  loss,g=bi.contrastive([[0,0,0]],[[True,False,False]]);self.assertAlmostEqual(loss,np.log(3));np.testing.assert_allclose(g,[[-2/3,1/3,1/3]])
 def test_false_negative(self):
  d=bi.demo();self.assertGreater(d['false_negative_gradient'][1],0);self.assertLess(d['multi_positive_gradient'][1],0)
 def test_score_shift(self):
  s=np.array([[2.,-1,4]]);y=[[True,False,True]]
  a,g=bi.contrastive(s,y);b,h=bi.contrastive(s+10000,y);self.assertAlmostEqual(a,b);np.testing.assert_allclose(g,h)
 def test_gradients(self):
  xq,xd,y=bi.fixture();rng=np.random.default_rng(8);wq=rng.normal(0,.2,(xq.shape[1],4));wd=rng.normal(0,.2,wq.shape)
  _,gs=bi.objective(wq,wd,xq,xd,y)
  for w,g in zip([wq,wd],gs):
   for index in [(0,0),(3,2),(9,1)]:
    old=w[index];eps=1e-5;w[index]=old+eps;a=bi.objective(wq,wd,xq,xd,y)[0];w[index]=old-eps;b=bi.objective(wq,wd,xq,xd,y)[0];w[index]=old
    self.assertAlmostEqual(g[index],(a-b)/(2*eps),places=8)
 def test_fit_and_cache(self):
  d=bi.train();self.assertLess(d['final_loss'],.04);self.assertLess(d['final_loss'],d['initial_loss']);self.assertEqual(d['top1'],[5,3,8]);self.assertLess(d['cached_max_error'],1e-12)
 def test_oov_and_empty(self):np.testing.assert_array_equal(bi.features(['','unknown'],{'known':0}),np.zeros((2,1)))
 def test_invalid_and_extreme(self):
  with self.assertRaises(ValueError):bi.contrastive([[1,2]],[[False,False]])
  loss,g=bi.contrastive([[-10000,10000]],[[True,False]]);self.assertAlmostEqual(loss,20000);self.assertTrue(np.isfinite(g).all())

class Sparse(unittest.TestCase):
 def test_pooling(self):
  w=np.array([[1.,2],[3.,-1]])
  for mode,factor in [('sum',2),('max',1)]:
   a,_=sparse.encode(w,[[0],[0,0]],mode);np.testing.assert_allclose(a[1],factor*a[0])
 def test_empty_and_expansion(self):
  w=np.array([[1.,2],[0.,1]]);a,_=sparse.encode(w,[[],[0]]);np.testing.assert_array_equal(a[0],[0,0]);self.assertGreater(a[1,1],0)
 def test_backprop_both_pooling(self):
  w=np.array([[.4,1.2],[1.7,-.3]]);seq=[[0,1,0],[]];g=np.array([[.3,-.7],[1.,1.]])
  for mode in ['sum','max']:
   _,cache=sparse.encode(w,seq,mode);analytic=sparse.backward(w,cache,g,mode)
   for index in np.ndindex(w.shape):
    old=w[index];eps=1e-5;w[index]=old+eps;a=(sparse.encode(w,seq,mode)[0]*g).sum();w[index]=old-eps;b=(sparse.encode(w,seq,mode)[0]*g).sum();w[index]=old
    self.assertAlmostEqual(analytic[index],(a-b)/(2*eps),places=8)
 def test_objective_gradient(self):
  w=np.random.default_rng(21).normal(0,.2,(10,10))+np.eye(10);_,g,_=sparse.objective(w,.07)
  for index in [(0,0),(1,4),(4,1),(8,8),(9,2)]:
   old=w[index];eps=1e-5;w[index]=old+eps;a=sparse.objective(w,.07)[0];w[index]=old-eps;b=sparse.objective(w,.07)[0];w[index]=old
   self.assertAlmostEqual(g[index],(a-b)/(2*eps),places=7)
 def test_training_tradeoff(self):
  runs=sparse.demo()['runs'];self.assertEqual([r['posting_products'] for r in runs],[60,52,30])
  for r in runs:self.assertLess(r['final_objective'],r['initial_objective']);self.assertEqual(r['top1'],[0,3,8])
  self.assertLess(runs[0]['rank_loss'],runs[2]['rank_loss'])
 def test_proxy_not_count(self):
  d=sparse.demo()['counterexample'];self.assertEqual(d['proxy'],[4.,2.]);self.assertEqual(d['active'],[1,2])
 def test_invalid(self):
  with self.assertRaises(ValueError):sparse.encode(np.eye(2),[[2]])
  with self.assertRaises(ValueError):sparse.objective(np.eye(10),-.1)

class Hybrid(unittest.TestCase):
 def test_rank_origin(self):
  self.assertEqual(hybrid.rrf([[7]],0),{7:1.});self.assertAlmostEqual(hybrid.rrf([[7]],60)[7],1/61)
 def test_missing(self):
  s=hybrid.rrf([[0,1],[1,2]],0);self.assertEqual(s,{0:1.,1:1.5,2:.5});self.assertEqual(hybrid.rrf([]),{})
 def test_scale(self):
  d=hybrid.demo();self.assertEqual(d['rrf'],d['rrf_scaled']);self.assertNotEqual(d['raw'],d['raw_scaled']);self.assertEqual(d['normalized'],d['normalized_scaled'])
 def test_shared_error(self):
  d=hybrid.demo();self.assertEqual(d['precision_at4'],[.5,.5,.75]);self.assertLess(d['rrf'].index(3),d['rrf'].index(4));self.assertEqual(d['depths'][1]['ids'][0],3)
 def test_candidate_ceiling(self):
  d=hybrid.demo();self.assertEqual([r['candidate_recall'] for r in d['depths']],[.5,1.,1.]);self.assertEqual(d['depths'][1]['relevance_recall'],.75)
 def test_constant_normalization(self):self.assertEqual(hybrid.blend({0:5.,1:5.},{0:2.,1:2.},normalize=True),{0:0.,1:0.})
 def test_invalid(self):
  with self.assertRaises(ValueError):hybrid.rrf([[0,0]])
  with self.assertRaises(ValueError):hybrid.rrf([[0]],-1)
  with self.assertRaises(ValueError):hybrid.blend({0:float('nan')},{})

class Cross(unittest.TestCase):
 def test_order_collision(self):
  self.assertEqual(set(cross.TRIPLES[0]),set(cross.TRIPLES[1]));_,_,f=cross.fixture();self.assertFalse(np.array_equal(f[0],f[1]))
 def test_candidates(self):self.assertEqual(cross.candidates(1,1),[0]);self.assertEqual(cross.candidates(1,2),[0,1])
 def test_gradient(self):
  x,y,_=cross.fixture();params=list(cross.initial());_,gs,_=cross.objective(params,x,y)
  for p,g,indices in zip(params,gs,[[(0,0),(8,9)],[(3,),(10,)],[(7,),(14,)],[()]]):
   for index in indices:
    old=p[index];eps=1e-6;p[index]=old+eps;a=cross.objective(params,x,y)[0];p[index]=old-eps;b=cross.objective(params,x,y)[0];p[index]=old
    self.assertAlmostEqual(g[index],(a-b)/(2*eps),places=7)
 def test_fit(self):
  first,last,_=cross.train();self.assertLess(last,.01);self.assertLess(last,first)
 def test_candidate_ceiling(self):
  d=cross.demo()['depths'];self.assertEqual([r['candidate_coverage'] for r in d],[4/6,1.,1.]);self.assertEqual([r['top1_accuracy'] for r in d],[4/6,1.,1.]);self.assertEqual([r['pair_evaluations'] for r in d],[6,12,36])
 def test_stable_loss(self):
  x,y,_=cross.fixture();params=list(cross.initial());params[-1]=np.array(10000.);loss,gs,_=cross.objective(params,x,y);self.assertTrue(np.isfinite(loss));self.assertTrue(all(np.isfinite(g).all() for g in gs))
 def test_invalid(self):
  with self.assertRaises(ValueError):cross.candidates(0,0)
  with self.assertRaises(ValueError):cross.train(-1)

if __name__=='__main__':unittest.main(verbosity=2)
