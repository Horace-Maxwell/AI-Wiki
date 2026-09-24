"""Independent geometry, control, information loss and full-seed prototype checks."""
from pathlib import Path
import importlib.util,json,os,unittest
from unittest.mock import patch
import numpy as np
from world_models_article_support import W as w
import math
RESULTS={}
class WorldTests(unittest.TestCase):
 def setUp(self):
  self.data=w.collect(11);self.model=w.fit(self.data,2)
 def test_zero_action_closed_form(self):
  initial=np.array([[-.3,.2],[.8,.5]]);s=initial.copy();total=np.zeros(2);v=initial[:,1]-initial[:,0]
  for _ in range(7):s,r=w.real_step(s,np.zeros(2));total+=r
  np.testing.assert_allclose(s[:,1],initial[:,1]+4*v*(1-.8**7),rtol=1e-13,atol=1e-13)
  ts=np.arange(1,8);vs=v[:,None]*.8**ts;xs=initial[:,1,None]+4*v[:,None]*(1-.8**ts)
  np.testing.assert_allclose(total,-np.sum(xs**2+.1*vs**2,axis=1),rtol=1e-13)
 def test_same_frame_different_future(self):
  states=np.array([[-.5,0],[.5,0]])
  np.testing.assert_array_equal(w.observe(states[0,1]),w.observe(states[1,1]))
  nxt,_=w.real_step(states,np.zeros(2));np.testing.assert_allclose(nxt[:,1],[.4,-.4])
  self.assertAlmostEqual(np.mean((nxt[:,1]-nxt[:,1].mean())**2),.16)
  self.assertFalse(np.array_equal(w.history(states)[0],w.history(states)[1]))
 def test_compression_orthogonality_and_translation(self):
  m=self.model;np.testing.assert_allclose(m['basis'].T@m['basis'],np.eye(2),atol=1e-14)
  obs=self.data['observation'];z=w.encode(m,obs)
  np.testing.assert_allclose(z@m['basis'].T+m['mean'],obs,atol=1e-14)
  moved={k:v.copy() for k,v in self.data.items()};shift=np.arange(8)*.3
  moved['observation']+=shift;moved['next_observation']+=shift
  translated=w.fit(moved,2)
  np.testing.assert_allclose(w.encode(translated,moved['observation']),z,atol=1e-13)
 def test_quadratic_basis_has_all_cross_terms(self):
  phi=w.design(np.array([[2.,3.]]),np.array([4.]))[0]
  np.testing.assert_array_equal(phi,[1,2,3,4,4,6,8,9,12,16])
  self.assertEqual(w.design(np.zeros((3,1)),np.zeros(3)).shape,(3,6))
 def test_exact_model_on_independent_queries(self):
  for seed in (19,200):
   d=w.collect(seed,97);metrics=w.diagnostics(self.model,d)
   self.assertTrue(all(v<1e-12 for v in metrics.values()))
 def test_open_loop_latent_rollout_matches_real(self):
  rng=np.random.default_rng(21);s=rng.normal(0,.3,(7,2));z=w.encode(self.model,w.history(s))
  for _ in range(30):
   a=rng.uniform(-1,1,7);z,r=w.predict(self.model,z,a);s,real=w.real_step(s,a)
   np.testing.assert_allclose(z,w.encode(self.model,w.history(s)),atol=1e-12)
   np.testing.assert_allclose(r,real,atol=1e-12)
 def test_observation_free_imagination(self):
  starts=w.encode(self.model,self.data['observation'][:4])
  with patch.object(w,'real_step',side_effect=AssertionError('real environment called')),patch.object(w,'history',side_effect=AssertionError('new observation requested')):
   result=w.optimize(self.model,starts,3,rounds=2,population=6,elites=2,horizon=4)
  self.assertEqual(result['model_transitions'],(1+2*6)*4*4)
 def test_single_step_control_against_analytic_optimum(self):
  initial=np.array([[.08,.1]]);z=w.encode(self.model,w.history(initial))
  result=w.optimize(self.model,z,2,rounds=18,population=64,elites=8,horizon=1)
  a=np.tanh(z@result['weights'][:-1]+result['weights'][-1])[0]
  optimum=-(.2*.1+.176*.02)/.054
  self.assertLess(abs(a-optimum),.005)
  _,best=w.real_step(initial,np.array([optimum]));actual=w.evaluate_real(self.model,result['weights'],initial,1)
  self.assertLess(actual[0]-best[0],1e-12);self.assertLess(best[0]-actual[0],2e-6)
 def test_policy_batch_and_true_transfer(self):
  initial=np.array([[0,.3],[.3,0],[.1,.1]]);start=w.encode(self.model,w.history(initial))
  policies=np.array([[.1,-.3,.2],[-.7,1.,0.]])
  values=w.imagined_returns(self.model,policies,start,9)
  for row,theta in zip(values,policies):np.testing.assert_allclose(row,w.evaluate_real(self.model,theta,initial,9),atol=1e-11)
 def test_rank_one_loss_is_not_hidden(self):
  compressed=w.fit(self.data,1);d=w.diagnostics(compressed,w.collect(500,128))
  self.assertGreater(d['reconstruction_rmse'],.05);self.assertGreater(d['next_observation_rmse'],.1)
  self.assertGreater(d['reward_rmse'],.1)
 def test_training_inputs_and_model_not_mutated(self):
  old={k:v.copy() for k,v in self.data.items()};before={k:v.copy() for k,v in self.model.items()}
  w.diagnostics(self.model,self.data);w.optimize(self.model,w.encode(self.model,self.data['observation'][:2]),1,rounds=1,population=3,elites=1,horizon=2)
  for k,v in old.items():np.testing.assert_array_equal(self.data[k],v)
  for k,v in before.items():np.testing.assert_array_equal(self.model[k],v)
 def test_invalid_contracts(self):
  for bad in (True,0,-1,1.5):
   with self.assertRaises(ValueError):w.collect(0,bad)
  for bad in (0,3,True):
   with self.assertRaises(ValueError):w.fit(self.data,bad)
  for state,a in (([0,np.nan],0),([0,0],1.1),([0,0],np.inf)):
   with self.assertRaises(ValueError):w.real_step(state,a)
  with self.assertRaises(ValueError):w.fit(w.collect(1,10),2)
  wrong={k:v.copy() for k,v in self.data.items()};wrong['reward'][0]=np.nan
  with self.assertRaises(ValueError):w.fit(wrong,2)
  same={k:np.zeros_like(v) for k,v in self.data.items()}
  with self.assertRaises(ValueError):w.fit(same,1)
  starts=w.encode(self.model,self.data['observation'][:2])
  with self.assertRaises(ValueError):w.optimize(self.model,starts,0,population=2,elites=3)
  with self.assertRaises(ValueError):w.imagined_returns(self.model,np.zeros(2),starts)
 def test_all_seeds_and_accounting(self):
  rows=[]
  for seed in range(8):
   r=w.experiment(seed);rows.append(r)
   self.assertEqual((r['training_queries'],r['heldout_queries'],r['evaluation_episodes'],r['horizon']),(256,128,32,20))
   for v in r['variants']:
    self.assertEqual(v['model_transitions'],184640)
    self.assertEqual(len(v['real_returns']),32);self.assertEqual(len(v['dream_returns']),32)
    self.assertTrue(np.isfinite(v['real_returns']).all())
    self.assertAlmostEqual(v['evaluation_real_mean'],np.mean(v['real_returns']))
    self.assertAlmostEqual(v['transfer_mae'],np.mean(abs(np.array(v['real_returns'])-v['dream_returns'])))
   self.assertLess(r['variants'][1]['transfer_mae'],1e-9)
  RESULTS['world-models']=rows

DERIVATIONS={}
class DerivationTests(unittest.TestCase):
 def test_gaussian_kl_against_numerical_log_density_integral(self):
  x=np.linspace(-10,10,200001);dx=x[1]-x[0]
  values=[]
  for mq,vq,mp,vp in [(1.,.25,0.,1.),(0.,1.,1.,.25)]:
   logq=-.5*(np.log(2*np.pi*vq)+(x-mq)**2/vq)
   logp=-.5*(np.log(2*np.pi*vp)+(x-mp)**2/vp)
   numeric=float(np.sum(np.exp(logq)*(logq-logp))*dx)
   formula=.5*(math.log(vp/vq)+(vq+(mq-mp)**2)/vp-1)
   self.assertAlmostEqual(numeric,formula,places=9);values.append(formula)
  self.assertAlmostEqual(values[0],.8181471805599453);self.assertAlmostEqual(values[1],2.8068528194400546)
  DERIVATIONS['gaussian_kl']=dict(forward=values[0],reverse=values[1])
 def test_negative_elbo_bound_and_posterior_equality(self):
  prior=np.array([.4,.6]);likelihood=np.array([.2,.8]);evidence=float(prior@likelihood)
  out=[]
  for posterior in (np.array([.5,.5]),prior*likelihood/evidence):
   bound=float(posterior@np.log(likelihood)-posterior@np.log(posterior/prior))
   gap=math.log(evidence)-bound;self.assertGreaterEqual(gap,-1e-14);out.append(gap)
  self.assertAlmostEqual(out[1],0);DERIVATIONS['elbo']=dict(log_evidence=math.log(evidence),gaps=out)
 def test_finite_lambda_boundary_and_termination(self):
  def backward(rewards,values,cont,lam,gamma=.9):
   g=values[-1];out=[]
   for r,v,c in zip(rewards[::-1],values[1:][::-1],cont[::-1]):
    g=r+gamma*c*((1-lam)*v+lam*g);out.append(g)
   return out[::-1]
  r=np.array([1.,2.]);v=np.array([0.,3.,4.]);c=np.ones(2)
  for lam in (0,.2,.5,.8,1):
   explicit=(1-lam)*(1+.9*3)+lam*(1+.9*2+.9**2*4)
   self.assertAlmostEqual(backward(r,v,c,lam)[0],explicit)
  half=backward(r,v,c,.5);full=backward(r,v,c,1);terminal=backward(r,v,np.array([1.,0.]),1)
  self.assertAlmostEqual(half[0],4.87);self.assertAlmostEqual(full[0],6.04);self.assertAlmostEqual(terminal[0],2.8)
  DERIVATIONS['lambda']=dict(half=half,full=full,terminal=terminal)

def tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015F_SEED_REPORT']) if 'AIWIKI_015F_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015f-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\n')
if __name__=='__main__':unittest.main()
