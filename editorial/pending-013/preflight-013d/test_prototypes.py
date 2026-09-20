import itertools,unittest
import numpy as np
import instruction as ins
import sft as sf
import lowrank as lr
import quantized as qu
import adapter as ad
import softprompt as pt

class Instruction(unittest.TestCase):
 def test_condition_resolves_conflict(self):
  w,_=ins.fit();x,y=ins.dataset();self.assertEqual(ins.accuracy(w,x,y),1)
  same=[(a,b) for a,b in zip(y[:4],y[4:]) if a!=b];self.assertEqual(len(same),2)
 def test_no_condition_ceiling(self):
  x,y=ins.dataset(conditioned=False);best=0
  for labels in itertools.product([0,1],repeat=4):best=max(best,np.mean(np.tile(labels,2)==y))
  self.assertEqual(best,.75);w,_=ins.fit(False);self.assertEqual(ins.accuracy(w,x,y),best)
 def test_template_changes_features_not_task(self):
  x,y=ins.dataset();xx,yy=ins.dataset(('please return first bit','please return second bit'));np.testing.assert_array_equal(x,xx);np.testing.assert_array_equal(y,yy)
 def test_unseen_keyword_is_not_semantics(self):
  d=ins.demo();self.assertEqual(d['unknown_word_accuracy'],.75);self.assertEqual(d['unseen_task_accuracy'],.75);self.assertEqual(d['new_template_accuracy'],1)
  np.testing.assert_array_equal(ins.features('report xor',[0,1]),ins.features('report unknown',[0,1]))
 def test_gradient(self):
  x,y=ins.dataset();w=np.linspace(-.2,.3,9);loss,g=ins.objective(w,x,y)
  for k in range(len(w)):
   h=np.zeros_like(w);h[k]=1e-5;value=(ins.objective(w+h,x,y)[0]-ins.objective(w-h,x,y)[0])/2e-5;self.assertAlmostEqual(g[k],value,places=8)
 def test_descent_and_initial_loss(self):
  _,history=ins.fit();self.assertAlmostEqual(history[0]['loss'],np.log(2));self.assertTrue(all(a['loss']>b['loss'] for a,b in zip(history,history[1:])))
 def test_invalid(self):
  for x in [[0],[1,np.nan]]:
   with self.assertRaises(ValueError):ins.features('first',x)
  with self.assertRaises(ValueError):ins.fit(steps=True)
  with self.assertRaises(ValueError):ins.dataset(('first',))

class SFT(unittest.TestCase):
 def test_shift_mask_and_eos(self):
  x,y,w=sf.examples();self.assertEqual(x.tolist(),[0,1,2,3,0,1,2,3,3,3]);self.assertEqual(y.tolist(),[1,2,3,4,1,2,3,3,3,4]);self.assertEqual(np.flatnonzero(w).tolist(),[2,3,6,7,8,9]);self.assertEqual(sum((y==4)&(w>0)),2)
 def test_weighting_hand(self):
  x,y,w=sf.examples();np.testing.assert_allclose(w[w>0],np.ones(6)/6)
  a,b,v=sf.examples(mode='sequence');np.testing.assert_allclose(v[[2,3,6,7,8,9]],[.25,.25,.125,.125,.125,.125]);self.assertAlmostEqual(v[:4].sum(),.5)
 def test_all_logits_gradient(self):
  z=np.random.default_rng(5).normal(size=(5,5));rows=sf.examples(mode='sequence');loss,g=sf.objective(z,rows)
  for k in np.ndindex(z.shape):
   h=np.zeros_like(z);h[k]=1e-5;value=(sf.objective(z+h,rows)[0]-sf.objective(z-h,rows)[0])/2e-5;self.assertAlmostEqual(g[k],value,places=8)
 def test_masked_positions_zero_direct_gradient(self):
  z=np.zeros((5,5));_,g=sf.objective(z,sf.examples());np.testing.assert_array_equal(g[:2],0)
  _,gall=sf.objective(z,sf.examples(include_prompt=True));self.assertGreater(np.linalg.norm(gall[:2]),0)
 def test_analytic_frequency_optima(self):
  for mode,expected in [('token',.5),('sequence',.6)]:
   z,p,h=sf.train(mode);self.assertAlmostEqual(p[3,4],expected,delta=.002);self.assertTrue(np.all(np.diff([r['loss'] for r in h])<0));np.testing.assert_array_equal(z[:2],0)
 def test_mask_is_not_context_deletion(self):
  x,y,w=sf.examples();self.assertEqual(x[2],2);self.assertEqual(y[2],3)
  z=np.zeros((5,5));self.assertAlmostEqual(sf.objective(z,(x,y,w))[0],np.log(5));self.assertEqual(np.count_nonzero(w),6)
 def test_invalid(self):
  for rows in [[],[([0,1],2)],[([0,6],1)]]:
   with self.assertRaises(ValueError):sf.examples(rows)
  with self.assertRaises(ValueError):sf.examples(mode='unknown')
  with self.assertRaises(ValueError):sf.objective(np.zeros((2,2)),sf.examples())

class LowRank(unittest.TestCase):
 def test_initial_function_and_gradient_asymmetry(self):
  a,b=lr.initialize(2);w0,d,x=lr.fixture();loss,ga,gb=lr.objective(a,b,w0,x,x@(w0+d).T);np.testing.assert_array_equal(b@a,0);np.testing.assert_array_equal(ga,0);self.assertGreater(np.linalg.norm(gb),0)
 def test_zero_both_is_stuck(self):
  r=lr.train(2,10,True);np.testing.assert_array_equal(r['a'],0);np.testing.assert_array_equal(r['b'],0);self.assertEqual(r['trace'][-1]['loss'],5.25/8)
 def test_factor_gradients(self):
  w0,d,x=lr.fixture();a,b=lr.initialize(2);b+=.13;y=x@(w0+d).T;loss,ga,gb=lr.objective(a,b,w0,x,y,scale=.7)
  for arr,g in [(a,ga),(b,gb)]:
   for k in np.ndindex(arr.shape):
    old=arr[k];arr[k]=old+1e-5;hi=lr.objective(a,b,w0,x,y,.7)[0];arr[k]=old-1e-5;lo=lr.objective(a,b,w0,x,y,.7)[0];arr[k]=old;self.assertAlmostEqual(g[k],(hi-lo)/2e-5,places=8)
 def test_svd_oracle_and_capacity(self):
  d=lr.demo()
  for r,expected in zip(d['runs'],[.15625,.03125,0.]):self.assertAlmostEqual(r['final_loss'],expected,places=10);self.assertEqual(r['update_rank'],r['rank']);self.assertAlmostEqual(r['oracle_loss'],expected)
 def test_merged_outputs_on_new_inputs(self):
  r=lr.train(2);x=np.random.default_rng(3).normal(size=(9,4));np.testing.assert_allclose(x@r['w0'].T+(x@r['a'].T)@r['b'].T,x@(r['w0']+r['b']@r['a']).T,atol=1e-14)
 def test_frozen_base_and_parameter_count(self):
  r=lr.train(2);np.testing.assert_array_equal(r['w0'],lr.fixture()[0]);self.assertEqual(r['a'].size+r['b'].size,16);self.assertEqual(r['w0'].size,16)
 def test_invalid(self):
  for rank in [0,5,True,1.5]:
   with self.assertRaises(ValueError):lr.initialize(rank)
  with self.assertRaises(ValueError):lr.train(2,steps=-1)

class Quantized(unittest.TestCase):
 def test_codebook_and_exact_entries(self):
  self.assertEqual(len(qu.NF4),16);self.assertTrue(np.all(np.diff(qu.NF4)>0));self.assertEqual(qu.NF4[7],0);a=qu.encode(qu.NF4,16);np.testing.assert_array_equal(qu.decode(a),qu.NF4);self.assertEqual(a['packed'].tolist(),[16,50,84,118,152,186,220,254])
 def test_odd_partial_and_zero_blocks(self):
  for n in [1,7,8,9]:
   a=qu.encode(np.zeros(n),8);self.assertEqual(a['packed'].nbytes,(n+1)//2);np.testing.assert_array_equal(qu.decode(a),0)
  a=qu.encode([0.,.2,1.,-.4,-1.],3);self.assertEqual(len(a['scales']),2);self.assertEqual(qu.decode(a).shape,(5,))
 def test_quantization_nearest_oracle(self):
  w=np.random.default_rng(2).normal(size=(3,5));s=qu.encode(w,4);d=qu.decode(s).ravel()
  for i,v in enumerate(w.ravel()):
   scale=s['scales'][i//4];self.assertAlmostEqual(abs(d[i]-v),min(abs(scale*q-v) for q in qu.NF4),places=14)
 def test_scale_proxy_and_accounting(self):
  codes,mean,radius,out=qu.quantize_scales([1.,1.,1.]);np.testing.assert_array_equal(codes,0);np.testing.assert_array_equal(out,1.)
  x=np.array([.3,.7,1.9]);c,m,r,o=qu.quantize_scales(x);self.assertLessEqual(max(abs(x-o)),r/254+1e-14)
  self.assertEqual(4+8/64+32/16384,4.126953125)
 def test_quantized_base_factor_gradient(self):
  rng=np.random.default_rng(3);base=qu.decode(qu.encode(rng.normal(size=(3,3)),4));a=rng.normal(size=(1,3));b=rng.normal(size=(3,1));x=np.eye(3);y=rng.normal(size=(3,3));loss,ga,gb=qu.objective(a,b,base,x,y)
  for arr,g in [(a,ga),(b,gb)]:
   for k in np.ndindex(arr.shape):
    old=arr[k];arr[k]=old+1e-5;hi=qu.objective(a,b,base,x,y)[0];arr[k]=old-1e-5;lo=qu.objective(a,b,base,x,y)[0];arr[k]=old;self.assertAlmostEqual(g[k],(hi-lo)/2e-5,places=8)
 def test_training_frozen_and_svd_bound(self):
  r=qu.demo();self.assertTrue(r['frozen']);self.assertEqual(r['packed_bytes'],18);self.assertLess(r['final_loss'],r['initial_loss']/10);self.assertAlmostEqual(r['final_loss'],r['rank2_oracle_loss'],places=9)
 def test_invalid(self):
  for x,b in [([],8),([np.nan],8),([1],0),([1],True)]:
   with self.assertRaises(ValueError):qu.encode(x,b)
  with self.assertRaises(ValueError):qu.quantize_scales([-1])

class Adapter(unittest.TestCase):
 def test_identity_and_gradient_asymmetry(self):
  p=ad.initialize();x=np.array([[1.,2.],[-1.,.3]]);y=x+.2;v,_=ad.forward(p,x);np.testing.assert_array_equal(v,x);_,g=ad.objective(p,x,y);np.testing.assert_array_equal(g['d'],0);self.assertGreater(np.linalg.norm(g['u']),0)
 def test_all_parameter_gradients(self):
  p=ad.initialize(zero_up=False);x=np.array([[.2,.5],[.7,-1.]]);y=x-.3;_,g=ad.objective(p,x,y)
  for name,a in p.items():
   for k in np.ndindex(a.shape):
    old=a[k];a[k]=old+1e-5;hi=ad.objective(p,x,y)[0];a[k]=old-1e-5;lo=ad.objective(p,x,y)[0];a[k]=old;self.assertAlmostEqual(g[name][k],(hi-lo)/2e-5,places=8)
 def test_input_jacobian(self):
  p=ad.teacher();x=np.array([.3,-.4]);j=ad.jacobian(p,x)
  for k in range(2):
   h=np.zeros(2);h[k]=1e-5;hi,_=ad.forward(p,(x+h)[None,:]);lo,_=ad.forward(p,(x-h)[None,:]);np.testing.assert_allclose(j[:,k],((hi-lo)/2e-5)[0],atol=1e-9)
 def test_training_beats_affine_and_grid(self):
  r=ad.demo();self.assertLess(r['trace'][-1]['loss'],1e-6);self.assertLess(r['grid_loss'],1e-6);self.assertGreater(r['affine_training_loss'],.005)
 def test_nonlinearity_blocks_affine_merge(self):
  r=ad.demo();self.assertGreater(r['nonaffinity'],.1)
  p=ad.teacher();p['u']*=0;p['bu']*=0;np.testing.assert_array_equal(ad.jacobian(p,np.zeros(2)),np.eye(2))
 def test_parameter_count(self):
  p=ad.initialize();self.assertEqual(sum(v.size for v in p.values()),2*2*1+2+1);self.assertEqual(2*768*64+768+64,99136)
 def test_determinism_and_bounds(self):
  a,_,_,ha=ad.train(0);b=ad.initialize()
  for k in a:np.testing.assert_array_equal(a[k],b[k])
  self.assertEqual(len(ha),1)
  with self.assertRaises(ValueError):ad.train(True)

class SoftPrompt(unittest.TestCase):
 def test_all_prompt_gradients(self):
  w=pt.frozen();p=np.array([[.2,-.1,.4],[-.2,.3,.6]]);x=np.array([[.2,.4,-.1],[1.,-.5,.3]]);target=np.array([[.7,.3],[.2,.8]]);_,g=pt.objective(p,x,target,w)
  for k in np.ndindex(p.shape):
   old=p[k];p[k]=old+1e-5;hi=pt.objective(p,x,target,w)[0];p[k]=old-1e-5;lo=pt.objective(p,x,target,w)[0];p[k]=old;self.assertAlmostEqual(g[k],(hi-lo)/2e-5,places=8)
 def test_frozen_weights_and_live_gradient(self):
  r=pt.demo();self.assertTrue(r['weights_unchanged']);self.assertGreater(r['gradient_norm'],.001);self.assertEqual(r['trainable'],6);self.assertEqual(r['frozen_parameters'],33)
 def test_kl_reduction(self):
  r=pt.demo();self.assertGreater(r['trace'][0]['kl'],.002);self.assertLess(r['trace'][-1]['kl'],r['trace'][0]['kl']/50);self.assertTrue(np.all(np.diff([x['loss'] for x in r['trace']])<0))
 def test_position_and_prompt_permutation(self):
  w=pt.frozen();p=np.array([[1.,-.5,.7],[-.7,.6,1.2]]);x=np.ones((1,3));a,_=pt.forward(p,x,w);b,_=pt.forward(p[::-1],x,w);self.assertGreater(np.max(abs(a-b)),1e-6)
 def test_zero_prompt_and_probability_simplex(self):
  x=np.eye(3);p,c=pt.forward(np.empty((0,3)),x,pt.frozen());np.testing.assert_allclose(p.sum(axis=1),1);self.assertTrue(np.all(p>0));np.testing.assert_array_equal(c['a'],np.ones((3,1)))
 def test_no_gradient_updates_are_not_learning(self):
  p,initial,w,x,target,h=pt.train(0);np.testing.assert_array_equal(p,initial);self.assertEqual(len(h),1);self.assertAlmostEqual(pt.objective(p,x,target,w)[0],h[0]['loss'])
 def test_invalid(self):
  for p in [np.zeros((5,3)),np.zeros((2,2)),np.full((1,3),np.nan)]:
   with self.assertRaises(ValueError):pt.forward(p,np.ones((1,3)),pt.frozen())
  with self.assertRaises(ValueError):pt.objective(np.ones((1,3)),np.ones((1,3)),np.array([[.2,.2]]),pt.frozen())

if __name__=='__main__':unittest.main(verbosity=2)
