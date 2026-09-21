"""Independent finite oracles and boundary checks; also loadable against embedded MDX."""
import itertools,math,unittest
import numpy as np
import factuality,calibration,distillation,merging,reasoning,limits

class Factuality(unittest.TestCase):
 def test_three_way_support(self):
  self.assertEqual([factuality.support(('k','v'),d) for d in [{},{'k':'v'},{'k':'w'}]],['unknown','supported','contradicted'])
 def test_independent_counts(self):
  r=factuality.consistency(('k','v'),[{'k':'v'},{'k':'w'},{}]);self.assertEqual([r[k] for k in ['match','conflict','missing']],[1,1,1]);self.assertAlmostEqual(r['inconsistency'],2/3)
 def test_joint_error(self):
  d=factuality.demo();r=d['claims'][0];self.assertEqual(r['inconsistency'],0);self.assertEqual(r['world'],'contradicted');self.assertEqual(r['document'],'supported')
 def test_detection(self):
  d=factuality.demo()['detection'];self.assertEqual([d[k] for k in ['tp','fp','fn','tn']],[1,2,1,1]);self.assertAlmostEqual(d['precision'],1/3);self.assertEqual(d['recall'],.5)
 def test_abstention(self):
  d=factuality.answered([False,False],[True,False]);self.assertEqual(d['coverage'],0);self.assertIsNone(d['accuracy_among_answers']);self.assertTrue(d['no_false_claims'])
 def test_degenerate_detection(self):
  d=factuality.detection([0,0],[0,0]);self.assertIsNone(d['precision']);self.assertIsNone(d['recall']);self.assertEqual(factuality.detection([.5],[1])['tp'],1)
 def test_domains(self):
  for args in [((),{}),(('x','y'),{'x':1})]:
   with self.assertRaises(ValueError):factuality.support(*args)
  with self.assertRaises(ValueError):factuality.consistency(('x','y'),[])
  with self.assertRaises(ValueError):factuality.detection([float('nan')],[1])

class Calibration(unittest.TestCase):
 def test_hand_metrics(self):
  d=calibration.metrics([.2,.8],[0,1],2);self.assertAlmostEqual(d['brier'],.04);self.assertAlmostEqual(d['nll'],-math.log(.8));self.assertAlmostEqual(d['ece_l1'],.2)
 def test_endpoints(self):
  self.assertEqual(calibration.metrics([0,1],[0,1])['nll'],0);self.assertTrue(math.isinf(calibration.metrics([0],[1])['nll']));self.assertTrue(math.isinf(calibration.metrics([1],[0])['nll']))
 def test_convex_solution(self):
  p,y=calibration.profile([54,61,71,86]);beta=calibration.fit(p,y);f=lambda b:calibration.metrics(calibration.scale(p,b),y)['nll'];self.assertLess(f(beta),f(1));self.assertLessEqual(f(beta),min(f(beta-.001),f(beta+.001)))
 def test_boundaries(self):
  self.assertEqual(calibration.fit([.8],[1]),10);self.assertEqual(calibration.fit([.8],[0]),.05);self.assertEqual(calibration.fit([.5],[1]),.05)
 def test_ranking_and_ties(self):
  p=[.2,.8,.8,.6];y=[0,1,0,1]
  for b in [.05,.4,2,10]:self.assertEqual(calibration.selective(p,y,.5)['indices'],calibration.selective(calibration.scale(p,b),y,.5)['indices'])
  self.assertEqual(calibration.selective(p,y,.5)['indices'],[1,2])
 def test_bins_cancel(self):
  self.assertAlmostEqual(calibration.metrics([.2,.8],[1,0],1)['ece_l1'],0);self.assertAlmostEqual(calibration.metrics([.2,.8],[1,0],2)['ece_l1'],.8)
 def test_domains(self):
  for p,y in [([],[]),([float('nan')],[0]),([.5],[2]),([1.1],[1])]:
   with self.assertRaises(ValueError):calibration.metrics(p,y)
  with self.assertRaises(ValueError):calibration.scale([0],1)
  with self.assertRaises(ValueError):calibration.metrics([.5],[0],0)

class Distillation(unittest.TestCase):
 def test_probability(self):
  for theta in [-20,-2,0,2,20]:
   p,q=distillation.distribution(theta);self.assertAlmostEqual(sum(q),1);np.testing.assert_allclose(q,[(1-p)**2,(1-p)*p,p*(1-p),p*p])
 def test_gradients(self):
  for mode in ['forward','reverse']:
   for theta in [-2,-.3,0,.7,2]:
    h=1e-5;num=(distillation.objective(theta+h,mode)[0]-distillation.objective(theta-h,mode)[0])/(2*h);self.assertAlmostEqual(num,distillation.objective(theta,mode)[1],places=7)
 def test_forward_optimum(self):
  r=distillation.train('forward',2);self.assertAlmostEqual(r['token_one'],.5,places=8);self.assertAlmostEqual(r['off_mode_mass'],.5)
 def test_reverse_modes(self):
  a=distillation.train('reverse',-2);b=distillation.train('reverse',2);self.assertAlmostEqual(a['token_one']+b['token_one'],1,places=8);self.assertLess(a['off_mode_mass'],.1);self.assertLess(a['reverse_kl'],distillation.objective(0,'reverse')[0])
 def test_symmetric_stationary(self):
  self.assertEqual(distillation.train('reverse',0)['token_one'],.5);self.assertLess(distillation.objective(.1,'reverse')[0],distillation.objective(0,'reverse')[0])
 def test_representable_teacher(self):
  p,q=distillation.distribution(.7)
  for mode in ['forward','reverse']:
   value,grad=distillation.objective(.7,mode,q);self.assertAlmostEqual(value,0);self.assertAlmostEqual(grad,0)
 def test_domains(self):
  for t in [float('nan'),21,True]:
   with self.assertRaises(ValueError):distillation.distribution(t)
  with self.assertRaises(ValueError):distillation.objective(0,'forward',[1,0,0,0])
  with self.assertRaises(ValueError):distillation.train('bad',0)

class Merging(unittest.TestCase):
 def test_permutation(self):
  d=merging.demo();np.testing.assert_allclose(d['model_a'],np.abs(d['x']));self.assertEqual(d['model_a'],d['model_b']);self.assertEqual(d['model_a'],d['aligned_parameter_mean']);self.assertAlmostEqual(d['naive_mse'],5/3)
 def test_trim(self):
  np.testing.assert_equal(merging.trim([[2,-2,1]],1/3),[[2,0,0]]);np.testing.assert_equal(merging.trim([[1,2]],0),[[0,0]]);np.testing.assert_equal(merging.trim([[1,2]],1),[[1,2]])
 def test_magnitude_vote(self):
  r=merging.ties([[3],[-1],[-1]],1);self.assertEqual(r['elected_sign'],[1]);self.assertEqual(r['delta'],[3])
 def test_cancel_zero(self):
  r=merging.ties([[2,0],[-2,0]],1);self.assertEqual(r['delta'],[0,0]);self.assertEqual(r['matching_counts'],[0,0])
 def test_known_merge(self):
  np.testing.assert_allclose(merging.demo()['ties']['delta'],[.75,-.55,-.5,0,.6,-.9]);self.assertEqual(merging.ties([[2],[-1]],1,0)['delta'],[0])
 def test_quadratic_identity(self):
  t=np.array([[1,2],[-3,4],[5,0]]);mean=t.mean(0);w=np.array([2.,3.]);self.assertAlmostEqual(merging.average_task_loss(w,t),merging.average_task_loss(mean,t)+float(np.mean((w-mean)**2)))
 def test_domains(self):
  for values,k in [([],1),([[float('inf')]],1),([[1]],-1),([[1]],float('nan'))]:
   with self.assertRaises(ValueError):merging.trim(values,k)

class Reasoning(unittest.TestCase):
 def test_exhaustive_small(self):
  for op,a,b in itertools.product(reasoning.OPS,range(1,6),range(1,6)):
   if op=='subtract' and b>a:continue
   r=reasoning.make(op,a,b);expected={'add':a+b,'subtract':a-b,'multiply':a*b}[op];self.assertEqual(r['answer'],expected);self.assertEqual(reasoning.grammar_solver(r['text']),expected)
 def test_numbers_change_answers(self):
  for op in reasoning.OPS:self.assertNotEqual(reasoning.make(op,4,3)['answer'],reasoning.make(op,5,3)['answer'])
 def test_equal_aggregate_different_slices(self):
  r=reasoning.demo()['results'];self.assertEqual(r['grammar']['accuracy'],1);self.assertEqual(r['memorized']['accuracy'],.75);self.assertEqual(r['sweeper']['accuracy'],.75);self.assertEqual(r['memorized']['by_variant']['numbers'],0);self.assertEqual(r['sweeper']['by_variant']['irrelevant'],0)
 def test_template_robustness(self):
  r=reasoning.demo()['results'];self.assertEqual([r[k]['all_variants_per_template'] for k in ['grammar','memorized','sweeper']],[1,0,0]);self.assertEqual(r['grammar']['templates'],3)
 def test_paired(self):
  self.assertEqual(reasoning.demo()['paired']['memorized_vs_sweeper'],dict(first_only=3,second_only=3,both=6))
 def test_abstention(self):
  self.assertIsNone(reasoning.grammar_solver('What is six plus four?'));r=reasoning.evaluate([dict(text='?',answer=1,variant='other',template='other')],reasoning.grammar_solver);self.assertEqual(r['coverage'],0);self.assertEqual(r['accuracy'],0)
 def test_domains(self):
  for args in [('subtract',1,2),('divide',2,1),('add',True,2)]:
   with self.assertRaises(ValueError):reasoning.make(*args)
  with self.assertRaises(ValueError):reasoning.evaluate([],reasoning.lookup)

class Limits(unittest.TestCase):
 def test_prior(self):
  for p in [0,.5,.9,1]:self.assertAlmostEqual(sum(limits.prior(p)),1)
 def test_exact_rules_bound(self):
  fields=['a','c'];p=limits.prior();keys=sorted(set(limits.observable(fields)));scores=[limits.evaluate(dict(zip(keys,answers)),fields,p) for answers in itertools.product([0,1],repeat=len(keys))];self.assertEqual(max(scores),limits.optimal(fields,p)[0]['accuracy_bound'])
 def test_information(self):
  self.assertEqual(limits.optimal(['a'],limits.prior())[0]['conditional_entropy'],1);self.assertEqual(limits.optimal(['a','b'],limits.prior())[0]['conditional_entropy'],0)
 def test_context(self):
  d=limits.demo()['bounds'];self.assertEqual(d['window2_early_a']['accuracy_bound'],.5);self.assertEqual(d['window2_reordered']['accuracy_bound'],1)
 def test_shift(self):
  d=limits.demo()['distribution_shift'];self.assertAlmostEqual(d['training'],.9);self.assertEqual(d['shifted'],.5);self.assertEqual(d['reversed'],0)
 def test_empty_and_full_observation(self):
  self.assertEqual(limits.optimal([],limits.prior())[0]['accuracy_bound'],.5);self.assertEqual(limits.optimal(['a','b','c'],limits.prior())[0]['accuracy_bound'],1)
 def test_domains(self):
  for fields,p in [(['x'],limits.prior()),(['a','a'],limits.prior()),(['a'],np.zeros(8))]:
   with self.assertRaises(ValueError):limits.optimal(fields,p)
  with self.assertRaises(ValueError):limits.window(['a'],0)

if __name__=='__main__':unittest.main(verbosity=2)
