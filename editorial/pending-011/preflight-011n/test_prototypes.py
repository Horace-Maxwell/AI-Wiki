"""Independent small-case oracles and all-parameter numerical gradients."""
from pathlib import Path
import copy,importlib.util,itertools,json,unittest
import numpy as np
ROOT=Path(__file__).resolve().parent

def load(name):
 s=importlib.util.spec_from_file_location(name,ROOT/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
mir=load('mir');generation=load('generation')

class MIRTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.output=mir.demo()
 def test_01_tone_and_features(self):
  x=mir.synth([69]);self.assertEqual(len(x),1024);self.assertLessEqual(abs(x).max(),.8)
  f=mir.features(x);self.assertEqual(f['chroma'].shape,(1,12));self.assertEqual(f['chroma'].argmax(),9);self.assertAlmostEqual(np.linalg.norm(f['chroma']),1)
 def test_02_octave_information_loss(self):
  f=mir.pool_power([[1,0],[0,1]],[440,880]);np.testing.assert_array_equal(f[0],f[1]);self.assertEqual(f[0,9],1)
  self.assertGreater(self.output['octave_chroma_distance'],0);self.assertLess(self.output['octave_chroma_distance'],.002)
 def test_03_semitone_boundary(self):
  boundary=440*2**(.5/12);r=mir.pool_power([[1,2,4]],[boundary*.999,boundary*1.001,0]);self.assertEqual(r[0,9],1);self.assertEqual(r[0,10],2);self.assertEqual(r.sum(),3)
 def test_04_silence_policy(self):
  r=mir.features(np.zeros(2048));np.testing.assert_array_equal(r['chroma'],0);self.assertFalse(r['non_silent'].any())
  with self.assertRaises(ValueError):mir.cost_matrix(r['chroma'],np.ones((2,12)))
 def test_05_flux_increase_only(self):
  f=mir.features(mir.synth([60,60,67]));self.assertEqual(f['flux'][0],0);self.assertAlmostEqual(f['flux'][1],0);self.assertGreater(f['flux'][2],0)
 def test_06_cosine_cost(self):
  x=np.eye(12)[:2];np.testing.assert_allclose(mir.cost_matrix(x,x),[[0,1],[1,0]])
  np.testing.assert_allclose(mir.cost_matrix(.3*x,.5*x),[[0,1],[1,0]])
 def test_07_subsequence_hand(self):
  c=np.array([[1,0,1,1],[1,1,0,1]],float);r=mir.subsequence(c)
  self.assertEqual((r['start'],r['end'],r['cost']),(1,2,0));self.assertEqual(r['path'],[(0,1),(1,2)])
 def test_08_independent_path_enumeration(self):
  def paths(c,i,j):
   if i==len(c)-1:best=c[i,j]
   else:best=float('inf')
   for di,dj in [(1,0),(0,1),(1,1)]:
    if i+di<len(c) and j+dj<c.shape[1]:best=min(best,c[i,j]+paths(c,i+di,j+dj))
   return best
  rng=np.random.default_rng(7)
  for _ in range(12):
   c=rng.integers(0,3,(3,4)).astype(float);expected=min(paths(c,0,j) for j in range(4));self.assertEqual(mir.subsequence(c)['cost'],expected)
 def test_09_ties_and_degenerate_path(self):
  r=mir.subsequence(np.zeros((3,4)));self.assertEqual(r['start'],0);self.assertEqual(r['end'],0);self.assertEqual(r['path'],[(0,0),(1,0),(2,0)])
  r=mir.subsequence([[1,.5,0]]);self.assertEqual(r['start'],2);self.assertEqual(r['end'],2)
 def test_10_audio_match_and_shift(self):
  r=self.output['aligned'];self.assertEqual(r['shift'],10);self.assertEqual((r['start'],r['end']),(3,8));self.assertLess(r['cost'],1e-6);self.assertGreater(self.output['without_transposition'],.1)
 def test_11_path_cost_and_monotonicity(self):
  r=self.output['aligned'];p=r['path'];c=np.array(r['local']);self.assertAlmostEqual(sum(c[i,j] for i,j in p),r['cost'])
  self.assertTrue(all(tuple(np.array(b)-a) in [(1,0),(0,1),(1,1)] for a,b in zip(p,p[1:])))
 def test_12_ranking_and_ap(self):
  self.assertEqual(self.output['ranking'][0],'transposed_stretched');self.assertEqual(self.output['evaluation']['ap'],1)
  r=mir.average_precision(['a','b','c','d'],{'a','c'});self.assertAlmostEqual(r['ap'],(1+2/3)/2)
 def test_13_ap_empty_and_invalid(self):
  self.assertIsNone(mir.average_precision(['a'],set())['ap'])
  for ranked,relevant in [(['a','a'],{'a'}),(['a'],{'b'}),([],set())]:
   with self.assertRaises(ValueError):mir.average_precision(ranked,relevant)
 def test_14_periodicity_arithmetic(self):
  x=np.zeros(64);x[::8]=1;r=mir.periodicity(x,16)
  self.assertEqual(r['raw'][7],7);self.assertEqual(r['raw'][15],6);self.assertEqual(r['bpm'][7],120);self.assertEqual(r['bpm'][15],60)
  self.assertEqual(r['overlap_normalized'][7],.125);self.assertEqual(r['overlap_normalized'][15],.125)
 def test_15_input_validation(self):
  np.testing.assert_array_equal(mir.synth(np.array([60],dtype=np.uint64)),mir.synth([60]))
  for p in [[],[30],[85],[True],[60.5]]:
   with self.assertRaises(ValueError):mir.synth(p)
  for x in [[0],np.zeros(1025),np.full(1024,np.nan),np.full(1024,2)]:
   with self.assertRaises(ValueError):mir.features(x)
  for x in [[],np.ones((2,2)),[float('inf')]*8]:
   with self.assertRaises(ValueError):mir.periodicity(x,16)
 def test_16_preserved_output(self):
  old=json.loads((ROOT/'mir.stdout.json').read_text());self.assertEqual(old['ranking'],self.output['ranking']);self.assertAlmostEqual(old['aligned']['cost'],self.output['aligned']['cost'],places=11)

class GenerationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.output=generation.demo()
 def test_01_all_143_gradients(self):
  p=generation.initialize();y=[0,3,4,8,0];eps=1e-6;r=generation.objective(y,p,1);count=0
  for key,value in p.items():
   for index in np.ndindex(value.shape):
    plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus[key][index]+=eps;minus[key][index]-=eps
    exact=(generation.objective(y,plus,1)['loss']-generation.objective(y,minus,1)['loss'])/(2*eps)
    self.assertAlmostEqual(exact,r['gradient'][key][index],places=7);count+=1
  self.assertEqual(count,143)
 def test_02_uniform_baseline(self):
  p={k:np.zeros_like(v) for k,v in generation.initialize().items()};r=generation.objective([0,1,8],p)
  self.assertAlmostEqual(r['loss'],np.log(9));np.testing.assert_allclose(r['probabilities'],1/9)
 def test_03_attention_masks(self):
  r=generation.objective([0,1,2,3],generation.initialize());np.testing.assert_allclose(r['attention'].sum(axis=1),1);np.testing.assert_array_equal(np.triu(r['attention'],1),0)
 def test_04_strict_target_shift(self):
  y=[0,1,2,3,4,5];z=y.copy();z[3]=8;p=generation.initialize();a=generation.objective(y,p);b=generation.objective(z,p)
  np.testing.assert_array_equal(a['logits'][:4],b['logits'][:4]);self.assertGreater(abs(a['logits'][4:]-b['logits'][4:]).max(),0)
 def test_05_relative_lag_saturation(self):
  p=generation.initialize();r=generation.objective([0]*12,p)
  self.assertGreater(abs(r['gradient']['relative'][7]).max(),0);self.assertEqual(r['gradient']['relative'].shape,(8,4))
 def test_06_condition_gradient(self):
  r=generation.objective([0,1,2],generation.initialize(),1);np.testing.assert_array_equal(r['gradient']['condition'][0],0)
  np.testing.assert_array_equal(r['gradient']['condition'][1],r['gradient']['bias'])
 def test_07_training_result(self):
  r=self.output['training'];self.assertLess(r['last'],r['first']);self.assertAlmostEqual(r['first'],2.157082199278487);self.assertAlmostEqual(r['last'],.9719227476165504)
 def test_08_reproducible_sampling(self):
  p=self.output['parameters'];a=generation.sample(p,0,[0],12,seed=3);self.assertEqual(a,generation.sample(p,0,[0],12,seed=3));self.assertEqual(a[0],0)
  self.assertNotEqual(a,generation.sample(p,1,[0],12,seed=3))
 def test_09_temperature_and_prefix(self):
  p=generation.initialize();self.assertEqual(generation.sample(p,prefix=[0,1],length=2),[0,1]);self.assertEqual(len(generation.sample(p,length=3,temperature=.1)),3)
  with self.assertRaises(ValueError):generation.sample(p,temperature=0)
 def test_10_fixed_grid_events(self):
  r=generation.note_events([0,8,3]);self.assertEqual([e['pitch'] for e in r],[60,64]);self.assertEqual(r[1]['start'],.5);self.assertEqual(r[1]['end'],.75);self.assertEqual(r[0]['velocity'],80)
  self.assertEqual(generation.note_events([8,8]),[])
 def test_11_delay_roundtrip(self):
  for t,k in itertools.product([1,2,4,16],[1,2,4]):
   codes=np.arange(t*k).reshape(t,k)%8;layout=generation.delay_pack(codes);self.assertEqual(layout.shape,(t+k-1,k));np.testing.assert_array_equal(generation.delay_unpack(layout,t),codes)
 def test_12_delay_known_layout(self):
  np.testing.assert_array_equal(generation.delay_pack([[0,1],[2,3]]),[[0,-1],[2,1],[-1,3]])
 def test_13_delay_missing_extra_tail(self):
  layout=generation.delay_pack([[0,1],[2,3]])
  for bad in [layout[:-1],np.array([[0,7],[2,1],[-1,3]]),np.array([[0,-1],[2,1],[-1,-1]])]:
   with self.assertRaises(ValueError):generation.delay_unpack(bad,2)
 def test_14_parallel_independence_counterexample(self):
  p=np.array(self.output['parallel_counterexample']['true_joint']);q=np.outer(p.sum(axis=1),p.sum(axis=0));np.testing.assert_array_equal(q,self.output['parallel_counterexample']['independent_joint']);self.assertEqual(q[p==0].sum(),.5)
 def test_15_input_boundaries(self):
  for x in [[],[9],[-1],[True],[1.2],list(range(65))]:
   with self.assertRaises(ValueError):generation.tokens(x)
  for c in [-1,2,True]:
   with self.assertRaises(ValueError):generation.objective([0],generation.initialize(),c)
  with self.assertRaises(ValueError):generation.parameters(dict(generation.initialize(),extra=1))
  bad=generation.initialize();bad['q']=np.full((4,4),np.iinfo(np.int64).min,dtype=np.int64)
  with self.assertRaises(ValueError):generation.parameters(bad)
 def test_16_conditional_distributions_and_json(self):
  p=self.output['condition_probabilities'];self.assertGreater(p['0'][3],p['1'][3]);self.assertGreater(p['1'][2],p['0'][2]);self.assertEqual(self.output['causal_prefix_error'],0);json.dumps(self.output,allow_nan=False)

if __name__=='__main__':unittest.main()
