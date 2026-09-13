"""Independent finite probability oracles, gradients and bounded-input checks."""
from pathlib import Path
import copy,importlib.util,itertools,json,math,unittest
from fractions import Fraction
import numpy as np
ROOT=Path(__file__).resolve().parent

def load(name):
 s=importlib.util.spec_from_file_location(name,ROOT/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
generative=load('generative');autoregressive=load('autoregressive')
class GenerativeTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=generative.demo()
 def test_01_states_and_bounds(self):
  self.assertEqual({tuple(x) for x in generative.states(3)},set(itertools.product([0,1],repeat=3)))
  for d in [0,11,True,2.0]:
   with self.assertRaises(ValueError):generative.states(d)
 def test_02_probability_validation(self):
  for p in [[],[True],[.2,.2],[-.1,1.1],[np.nan],[np.inf],[[1]]]:
   with self.assertRaises(ValueError):generative.probabilities(p)
 def test_03_independent_marginals(self):
  r=self.r;x=np.array(r['states']);q=np.array(r['models']['independent']);np.testing.assert_allclose(q,1/8);np.testing.assert_allclose(q@x,[.5,.5,.5]);self.assertEqual(q[[0,7]].sum(),.25)
 def test_04_product_distribution_oracle(self):
  theta=[Fraction(1,4),Fraction(2,3),Fraction(3,5)];expected=[math.prod(t if x else 1-t for t,x in zip(theta,row)) for row in itertools.product([0,1],repeat=3)]
  np.testing.assert_allclose(generative.bernoulli([float(x) for x in theta]),[float(x) for x in expected]);self.assertEqual(sum(expected),1)
 def test_05_bernoulli_endpoints(self):
  np.testing.assert_array_equal(generative.bernoulli([0,1]),[0,1,0,0])
  for t in [[True],[float('nan')],[1.1],[-.01],[[.5]]]:
   with self.assertRaises(ValueError):generative.bernoulli(t)
 def test_06_mixture_hand(self):
  q=generative.mixture([.5,.5],[[.1]*3,[.9]*3]);np.testing.assert_allclose(q,[.365,.045,.045,.045,.045,.045,.045,.365]);self.assertAlmostEqual(q.sum(),1)
 def test_07_mixture_invalid(self):
  for w,t in [([1],[[.5],[.5]]),([.5,.5],[[.5],[1.1]]),([1],[.5])]:
   with self.assertRaises(ValueError):generative.mixture(w,t)
 def test_08_entropy_nll_kl_and_tv(self):
  r=self.r['metrics']['independent'];self.assertAlmostEqual(r['entropy'],math.log(2));self.assertAlmostEqual(r['nll'],math.log(8));self.assertAlmostEqual(r['kl'],math.log(4));self.assertAlmostEqual(r['total_variation'],.75)
 def test_09_support_failure_not_zero(self):
  r=self.r['metrics']['memorizer'];self.assertTrue(r['support_failure']);self.assertIsNone(r['nll']);self.assertIsNone(r['kl']);self.assertEqual(r['valid_mass'],1);self.assertEqual(r['total_variation'],.5)
 def test_10_em_monotonic_and_feasible(self):
  for floor in [.05,.4]:
   r=generative.fit_mixture(self.r['truth'],floor=floor);self.assertTrue(np.all(np.diff(r['history'])<=1e-12));self.assertTrue(np.all((r['theta']>=floor)&(r['theta']<=1-floor)))
 def test_11_em_first_update(self):
  r=generative.fit_mixture(self.r['truth'],steps=1);np.testing.assert_allclose(r['theta'],[[.05]*3,[.95]*3]);np.testing.assert_allclose(r['weights'],[.5,.5]);self.assertAlmostEqual(r['distribution'][0],.42875)
 def test_12_em_zero_and_invalid(self):
  self.assertEqual(len(generative.fit_mixture(self.r['truth'],steps=0)['history']),1)
  for s,f in [(-1,.05),(201,.05),(1,0),(1,.5),(True,.05)]:
   with self.assertRaises(ValueError):generative.fit_mixture(self.r['truth'],steps=s,floor=f)
 def test_13_sampling(self):
  q=self.r['models']['latent_mixture'];a=generative.sample(q);np.testing.assert_array_equal(a,generative.sample(q));self.assertAlmostEqual(a.sum(),1);self.assertLess(abs(a-q).sum()/2,.05)
  with self.assertRaises(ValueError):generative.sample(q,count=0)
 def test_14_dimension_bound(self):
  r=generative.high_dimensional_mix();self.assertAlmostEqual(r['valid_sample_mass'],.01);self.assertAlmostEqual(r['excess_nll_per_dimension'],math.log(100)/128);self.assertLess(r['excess_nll_per_dimension'],.036)
  for d in [2,3,8,128]:
   r=generative.high_dimensional_mix(d);self.assertLessEqual(r['excess_nll_per_dimension'],r['bound_per_dimension']+1e-14)
 def test_15_small_mixture_matches_enumeration(self):
  p=np.zeros(8);p[[0,7]]=.5;q=.01*p+.99/8;r=generative.high_dimensional_mix(3);self.assertAlmostEqual(r['valid_sample_mass'],q[[0,7]].sum());self.assertAlmostEqual(r['nll'],-np.log(q[0]))
 def test_16_validity_is_declared(self):
  p=np.ones(2)/2
  with self.assertRaises(ValueError):generative.metrics(p,p,[1,0])
  self.assertEqual(generative.metrics(p,p,np.array([False,False]))['valid_mass'],0)
class AutoregressiveTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.r=autoregressive.demo()
 def test_01_all_74_gradients(self):
  p=autoregressive.initialize();x=autoregressive.all_states();w=autoregressive.target();r=autoregressive.objective(x,p,w);eps=1e-6;count=0
  for k,a in p.items():
   for idx in np.ndindex(a.shape):
    plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[k][idx]+=eps;minus[k][idx]-=eps
    expected=(autoregressive.objective(x,plus,w)['loss']-autoregressive.objective(x,minus,w)['loss'])/(2*eps)
    self.assertAlmostEqual(expected,r['gradient'][k][idx],places=7);count+=1
  self.assertEqual(count,74)
 def test_02_uniform_normalization(self):
  p={k:np.zeros_like(v) for k,v in autoregressive.initialize().items()};r=autoregressive.objective(autoregressive.all_states(),p);np.testing.assert_allclose(np.exp(r['log_joint']),1/16);self.assertAlmostEqual(r['loss'],math.log(16))
 def test_03_every_order_normalized(self):
  for permutation in itertools.permutations(range(4)):
   q=np.exp(autoregressive.objective(autoregressive.all_states(),autoregressive.initialize(),permutation=permutation)['log_joint']);self.assertAlmostEqual(q.sum(),1,places=12)
 def test_04_mask_reachability(self):
  for sequence in itertools.permutations(range(4)):
   mask,degree,h=autoregressive.masks(sequence);reach=mask['w'].astype(int)@mask['v'].astype(int)+mask['a'];self.assertTrue(np.all(reach[degree[:,None]>=degree]==0));self.assertFalse(mask['v'][:,degree.argmin()].any())
 def test_05_causal_flip_all_inputs(self):
  x=autoregressive.all_states();p=autoregressive.initialize();base=autoregressive.objective(x,p)['probabilities']
  for i in range(4):
   changed=x.copy();changed[:,i]=1-changed[:,i];q=autoregressive.objective(changed,p)['probabilities'];np.testing.assert_array_equal(q[:,:i+1],base[:,:i+1])
 def test_06_masked_parameters_have_zero_gradient(self):
  p=autoregressive.initialize();r=autoregressive.objective(autoregressive.all_states(),p);mask,_,_=autoregressive.masks()
  for k in mask:np.testing.assert_array_equal(r['gradient'][k][~mask[k]],0)
 def test_07_masked_parameter_change_has_no_effect(self):
  p=autoregressive.initialize();x=autoregressive.all_states();r=autoregressive.objective(x,p);mask,_,_=autoregressive.masks()
  for k in mask:p[k][~mask[k]]=19
  np.testing.assert_array_equal(autoregressive.objective(x,p)['log_joint'],r['log_joint'])
 def test_08_training_and_target_entropy(self):
  r=self.r;self.assertLess(r['training']['last'],r['training']['first']);p=np.array(r['target']);q=np.array(r['distribution']);h=-p@np.log(p);self.assertGreaterEqual(r['training']['last']+1e-12,h);self.assertAlmostEqual(r['training']['last'],-p@np.log(q))
 def test_09_joint_from_sequential_conditionals(self):
  x=autoregressive.all_states();p={k:np.array(v) for k,v in self.r['parameters'].items()};q=[]
  for row in x:
   prefix=np.zeros((1,4));product=1.
   for j in range(4):
    probability=autoregressive.objective(prefix,p)['probabilities'][0,j];product*=probability if row[j] else 1-probability;prefix[0,j]=row[j]
   q.append(product)
  np.testing.assert_allclose(q,self.r['distribution'],atol=1e-14)
 def test_10_sampling(self):
  p={k:np.array(v) for k,v in self.r['parameters'].items()};a=autoregressive.sample(p,count=10);np.testing.assert_array_equal(a,autoregressive.sample(p,count=10));self.assertLess(np.abs(np.array(self.r['sampled'])-self.r['distribution']).sum()/2,.05)
 def test_11_leaky_is_not_joint(self):
  r=autoregressive.leaky_identity(4);expected=(2/(1+math.exp(-4)))**4;self.assertAlmostEqual(r['total'],expected);self.assertGreater(r['total'],14);self.assertLess(r['per_row_reconstruction_nll'],.08)
 def test_12_published_nade_pseudocode_counterexample(self):
  # The PDF prints initial p=0 and a plus instead of the Bernoulli product.
  self.assertEqual(0*math.prod([.5]*4),0);self.assertEqual(sum([(.5+1)**4]*16),3**4)
  self.assertEqual(sum([math.prod([.5]*4)]*16),1)
 def test_13_parameter_and_binary_bounds(self):
  p=autoregressive.initialize()
  for x in [[],[[0]*3],[[True]*4],[[2]*4],[[np.nan]*4]]:
   with self.assertRaises(ValueError):autoregressive.objective(x,p)
  p['a']=np.full((4,4),np.iinfo(np.int64).min)
  with self.assertRaises(ValueError):autoregressive.parameters(p)
 def test_14_order_and_training_validation(self):
  for o in [[0,0,2,3],[0,1,2],[0.,1.,2.,3.],[True,False,True,False]]:
   with self.assertRaises(ValueError):autoregressive.masks(o)
  for n,rate in [(-1,.1),(1001,.1),(2,0),(2,1),(True,.1)]:
   with self.assertRaises(ValueError):autoregressive.fit(n,rate)
 def test_15_reverse_is_valid_but_different(self):
  self.assertAlmostEqual(self.r['reversed_total'],1);self.assertGreater(np.max(abs(np.array(self.r['reversed_distribution'])-self.r['distribution'])),.01)
 def test_16_invalid_weights_sampling_and_stability(self):
  p=autoregressive.initialize();x=autoregressive.all_states()
  for w in [np.zeros(16),np.ones(15)/15,np.full(16,np.nan)]:
   with self.assertRaises(ValueError):autoregressive.objective(x,p,w)
  with self.assertRaises(ValueError):autoregressive.sample(p,count=0)
  p['c']=np.array([-20,20,-20,20]);self.assertTrue(np.isfinite(autoregressive.objective(x,p)['log_joint']).all())
if __name__=='__main__':unittest.main()
